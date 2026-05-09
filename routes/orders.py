from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Shop, SubShop, MenuItem, Order, OrderItem
from auth_utils import get_current_user, shop_admin_required

bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@bp.post("")
@jwt_required()
def create_order():
    user = get_current_user()
    if not user:
        return jsonify({"error": "User not found"}), 401

    data = request.get_json() or {}
    shop_code = (data.get("shop_code") or "").upper()
    shop = Shop.query.filter_by(code=shop_code).first()
    if not shop:
        return jsonify({"error": "Invalid shop"}), 400

    sub_shop_id = data.get("sub_shop_id")
    if sub_shop_id:
        sub_shop = SubShop.query.get(sub_shop_id)
        if not sub_shop or sub_shop.shop_id != shop.id:
            return jsonify({"error": "Invalid sub-shop"}), 400

    items = data.get("items") or []
    if not items:
        return jsonify({"error": "Cart is empty"}), 400

    order_type = data.get("order_type", "pickup")
    if order_type not in ("pickup", "delivery"):
        return jsonify({"error": "Invalid order type"}), 400

    delivery_address = data.get("delivery_address")
    if order_type == "delivery" and not delivery_address:
        return jsonify({"error": "Delivery address required"}), 400

    payment_method = data.get("payment_method", "cash")
    if payment_method not in ("cash", "mock_card", "ecocash"):
        return jsonify({"error": "Invalid payment method"}), 400

    order = Order(
        user_id=user.id,
        shop_id=shop.id,
        sub_shop_id=sub_shop_id,
        order_type=order_type,
        delivery_address=delivery_address,
        payment_method=payment_method,
        notes=data.get("notes"),
        total=0,
    )
    db.session.add(order)
    db.session.flush()

    total = 0.0
    for it in items:
        menu_item = MenuItem.query.get(it.get("menu_item_id"))
        if not menu_item or menu_item.shop_id != shop.id:
            db.session.rollback()
            return jsonify({"error": f"Invalid menu item {it.get('menu_item_id')}"}), 400
        qty = max(1, int(it.get("quantity", 1)))
        line_total = menu_item.price * qty
        total += line_total
        order_item = OrderItem(
            order_id=order.id,
            menu_item_id=menu_item.id,
            quantity=qty,
            unit_price=menu_item.price,
            item_name=menu_item.name,
        )
        db.session.add(order_item)

    if order_type == "delivery":
        total += 3.00  # flat delivery fee

    order.total = round(total, 2)
    db.session.commit()
    return jsonify(order.to_dict()), 201


@bp.get("/mine")
@jwt_required()
def my_orders():
    user = get_current_user()
    orders = Order.query.filter_by(user_id=user.id).order_by(Order.created_at.desc()).all()
    return jsonify([o.to_dict() for o in orders])


@bp.get("/shop/<string:code>")
def shop_orders(code):
    @shop_admin_required(code)
    def _inner():
        shop = Shop.query.filter_by(code=code.upper()).first()
        if not shop:
            return jsonify({"error": "Shop not found"}), 404
        orders = (
            Order.query.filter_by(shop_id=shop.id)
            .order_by(Order.created_at.desc())
            .all()
        )
        return jsonify([o.to_dict(include_user=True) for o in orders])

    return _inner()


@bp.put("/<int:order_id>/status")
def update_status(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    shop = Shop.query.get(order.shop_id)

    @shop_admin_required(shop.code)
    def _inner():
        data = request.get_json() or {}
        status = data.get("status")
        valid = ["pending", "confirmed", "preparing", "ready", "completed", "cancelled"]
        if status not in valid:
            return jsonify({"error": "Invalid status"}), 400
        order.status = status
        db.session.commit()
        return jsonify(order.to_dict(include_user=True))

    return _inner()
