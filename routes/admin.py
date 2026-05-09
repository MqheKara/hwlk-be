from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from sqlalchemy import func
from models import db, User, Shop, Order, OrderItem, Booking, MenuItem
from auth_utils import role_required, get_current_user

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _shop_filter(shop_code: str | None):
    if shop_code:
        shop = Shop.query.filter_by(code=shop_code.upper()).first()
        if shop:
            return shop.id
    return None


@bp.get("/analytics")
@role_required("rb_admin", "hw_admin")
def analytics():
    user = get_current_user()
    shop_code = request.args.get("shop_code")
    # Shop admins are restricted to their own shop
    if user.role == "rb_admin":
        shop_code = "RB"
    elif user.role == "hw_admin":
        shop_code = "HW"

    shop_id = _shop_filter(shop_code)

    order_q = Order.query
    booking_q = Booking.query
    if shop_id:
        order_q = order_q.filter_by(shop_id=shop_id)
        booking_q = booking_q.filter_by(shop_id=shop_id)

    total_orders = order_q.count()
    total_revenue = (
        db.session.query(func.coalesce(func.sum(Order.total), 0))
        .filter(*([Order.shop_id == shop_id] if shop_id else []))
        .scalar()
        or 0
    )
    total_bookings = booking_q.count()
    total_users = User.query.filter_by(role="customer").count()

    # Orders per day for the last 14 days
    since = datetime.utcnow() - timedelta(days=14)
    orders_by_day = (
        db.session.query(
            func.date(Order.created_at).label("day"),
            func.count(Order.id).label("count"),
            func.coalesce(func.sum(Order.total), 0).label("revenue"),
        )
        .filter(Order.created_at >= since)
        .filter(*([Order.shop_id == shop_id] if shop_id else []))
        .group_by(func.date(Order.created_at))
        .order_by(func.date(Order.created_at))
        .all()
    )

    orders_by_status = (
        db.session.query(Order.status, func.count(Order.id))
        .filter(*([Order.shop_id == shop_id] if shop_id else []))
        .group_by(Order.status)
        .all()
    )

    # Top items
    top_items_q = (
        db.session.query(
            MenuItem.name,
            func.sum(OrderItem.quantity).label("total_qty"),
        )
        .join(OrderItem, OrderItem.menu_item_id == MenuItem.id)
        .join(Order, OrderItem.order_id == Order.id)
    )
    if shop_id:
        top_items_q = top_items_q.filter(Order.shop_id == shop_id)
    top_items = (
        top_items_q.group_by(MenuItem.name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(5)
        .all()
    )

    return jsonify({
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "total_bookings": total_bookings,
        "total_users": total_users,
        "orders_by_day": [
            {"day": str(r.day), "count": r.count, "revenue": float(r.revenue)}
            for r in orders_by_day
        ],
        "orders_by_status": [
            {"status": s, "count": c} for s, c in orders_by_status
        ],
        "top_items": [{"name": n, "qty": int(q)} for n, q in top_items],
        "shop_code": shop_code,
    })


@bp.get("/users")
@role_required()  # superuser only
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify([u.to_dict() for u in users])


@bp.put("/users/<int:user_id>/role")
@role_required()  # superuser only
def update_user_role(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    data = request.get_json() or {}
    role = data.get("role")
    if role not in ("customer", "rb_admin", "hw_admin", "superuser"):
        return jsonify({"error": "Invalid role"}), 400
    user.role = role
    db.session.commit()
    return jsonify(user.to_dict())


@bp.get("/overview")
@role_required()  # superuser only
def overview():
    """Combined analytics for both shops, for the superuser dashboard."""
    result = {}
    for shop in Shop.query.all():
        order_count = Order.query.filter_by(shop_id=shop.id).count()
        revenue = (
            db.session.query(func.coalesce(func.sum(Order.total), 0))
            .filter(Order.shop_id == shop.id)
            .scalar()
            or 0
        )
        booking_count = Booking.query.filter_by(shop_id=shop.id).count()
        pending_orders = Order.query.filter_by(
            shop_id=shop.id, status="pending"
        ).count()
        result[shop.code] = {
            "orders": order_count,
            "revenue": float(revenue),
            "bookings": booking_count,
            "pending_orders": pending_orders,
        }
    result["users"] = User.query.count()
    return jsonify(result)
