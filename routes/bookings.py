from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Shop, Booking
from auth_utils import get_current_user, shop_admin_required

bp = Blueprint("bookings", __name__, url_prefix="/api/bookings")


@bp.post("")
@jwt_required()
def create_booking():
    user = get_current_user()
    if not user:
        return jsonify({"error": "User not found"}), 401

    data = request.get_json() or {}
    shop_code = (data.get("shop_code") or "").upper()
    shop = Shop.query.filter_by(code=shop_code).first()
    if not shop:
        return jsonify({"error": "Invalid shop"}), 400

    try:
        party_size = int(data.get("party_size", 0))
    except ValueError:
        return jsonify({"error": "Invalid party size"}), 400
    if party_size < 1:
        return jsonify({"error": "Party size must be at least 1"}), 400

    # RB enforces a max party size; redirect suggestion is handled in frontend
    if shop.code == "RB" and party_size > shop.max_party_size:
        return jsonify({
            "error": (
                f"Roasted Bean only seats up to {shop.max_party_size}. "
                "Try Hillside Walk for larger groups."
            ),
            "suggest_shop": "HW",
        }), 400

    booking_type = data.get("booking_type", "table")
    if booking_type not in ("table", "event"):
        return jsonify({"error": "Invalid booking type"}), 400
    # RB doesn't host events — coerce to a table booking.
    if shop.code == "RB":
        booking_type = "table"

    booking_date_str = data.get("booking_date")
    try:
        booking_date = datetime.fromisoformat(booking_date_str)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid booking date"}), 400

    if booking_date < datetime.utcnow():
        return jsonify({"error": "Booking date must be in the future"}), 400

    table_type = data.get("table_type", "indoor")
    if shop.code == "RB":
        table_type = "indoor"  # RB only has indoor/intimate tables
    elif table_type not in ("indoor", "outdoor", "pool"):
        return jsonify({"error": "Invalid table type"}), 400

    booking = Booking(
        user_id=user.id,
        shop_id=shop.id,
        booking_type=booking_type,
        party_size=party_size,
        booking_date=booking_date,
        duration_hours=float(data.get("duration_hours", 2.0)),
        table_type=table_type,
        notes=data.get("notes"),
    )
    db.session.add(booking)
    db.session.commit()
    return jsonify(booking.to_dict()), 201


@bp.get("/mine")
@jwt_required()
def my_bookings():
    user = get_current_user()
    bookings = (
        Booking.query.filter_by(user_id=user.id)
        .order_by(Booking.booking_date.desc())
        .all()
    )
    return jsonify([b.to_dict() for b in bookings])


@bp.get("/shop/<string:code>")
def shop_bookings(code):
    @shop_admin_required(code)
    def _inner():
        shop = Shop.query.filter_by(code=code.upper()).first()
        if not shop:
            return jsonify({"error": "Shop not found"}), 404
        bookings = (
            Booking.query.filter_by(shop_id=shop.id)
            .order_by(Booking.booking_date.desc())
            .all()
        )
        return jsonify([b.to_dict(include_user=True) for b in bookings])

    return _inner()


@bp.put("/<int:booking_id>/status")
def update_status(booking_id):
    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({"error": "Booking not found"}), 404
    shop = Shop.query.get(booking.shop_id)

    @shop_admin_required(shop.code)
    def _inner():
        data = request.get_json() or {}
        status = data.get("status")
        valid = ["pending", "confirmed", "cancelled", "completed"]
        if status not in valid:
            return jsonify({"error": "Invalid status"}), 400
        booking.status = status
        db.session.commit()
        return jsonify(booking.to_dict(include_user=True))

    return _inner()
