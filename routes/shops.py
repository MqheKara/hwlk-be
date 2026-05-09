from flask import Blueprint, request, jsonify
from models import db, Shop, SubShop, MenuItem
from auth_utils import shop_admin_required

bp = Blueprint("shops", __name__, url_prefix="/api/shops")


@bp.get("")
def list_shops():
    shops = Shop.query.all()
    return jsonify([s.to_dict() for s in shops])


@bp.get("/<string:code>")
def get_shop(code):
    shop = Shop.query.filter_by(code=code.upper()).first()
    if not shop:
        return jsonify({"error": "Shop not found"}), 404
    return jsonify(shop.to_dict())


@bp.get("/<string:code>/menu")
def get_menu(code):
    shop = Shop.query.filter_by(code=code.upper()).first()
    if not shop:
        return jsonify({"error": "Shop not found"}), 404
    sub_shop_code = request.args.get("sub_shop")
    query = MenuItem.query.filter_by(shop_id=shop.id)
    if sub_shop_code:
        sub_shop = SubShop.query.filter_by(shop_id=shop.id, code=sub_shop_code).first()
        if not sub_shop:
            return jsonify([])
        query = query.filter_by(sub_shop_id=sub_shop.id)
    items = query.order_by(MenuItem.category, MenuItem.name).all()
    return jsonify([i.to_dict() for i in items])


@bp.get("/<string:code>/sub-shops")
def get_sub_shops(code):
    shop = Shop.query.filter_by(code=code.upper()).first()
    if not shop:
        return jsonify({"error": "Shop not found"}), 404
    return jsonify([s.to_dict() for s in shop.sub_shops])


@bp.get("/<string:code>/sub-shops/<string:sub_code>")
def get_sub_shop(code, sub_code):
    shop = Shop.query.filter_by(code=code.upper()).first()
    if not shop:
        return jsonify({"error": "Shop not found"}), 404
    sub_shop = SubShop.query.filter_by(shop_id=shop.id, code=sub_code).first()
    if not sub_shop:
        return jsonify({"error": "Sub-shop not found"}), 404
    return jsonify(sub_shop.to_dict())


# --- Admin: menu management ---
@bp.post("/<string:code>/menu")
def create_menu_item(code):
    @shop_admin_required(code)
    def _inner():
        shop = Shop.query.filter_by(code=code.upper()).first()
        if not shop:
            return jsonify({"error": "Shop not found"}), 404
        data = request.get_json() or {}
        sub_shop_id = data.get("sub_shop_id")
        if sub_shop_id:
            sub_shop = SubShop.query.get(sub_shop_id)
            if not sub_shop or sub_shop.shop_id != shop.id:
                return jsonify({"error": "Invalid sub-shop"}), 400
        item = MenuItem(
            shop_id=shop.id,
            sub_shop_id=sub_shop_id,
            name=data.get("name"),
            description=data.get("description"),
            price=float(data.get("price", 0)),
            category=data.get("category"),
            image_url=data.get("image_url"),
            available=data.get("available", True),
        )
        db.session.add(item)
        db.session.commit()
        return jsonify(item.to_dict()), 201

    return _inner()


@bp.put("/<string:code>/menu/<int:item_id>")
def update_menu_item(code, item_id):
    @shop_admin_required(code)
    def _inner():
        shop = Shop.query.filter_by(code=code.upper()).first()
        item = MenuItem.query.filter_by(id=item_id, shop_id=shop.id).first()
        if not item:
            return jsonify({"error": "Item not found"}), 404
        data = request.get_json() or {}
        for field in ("name", "description", "category", "image_url", "available"):
            if field in data:
                setattr(item, field, data[field])
        if "price" in data:
            item.price = float(data["price"])
        if "sub_shop_id" in data:
            item.sub_shop_id = data["sub_shop_id"]
        db.session.commit()
        return jsonify(item.to_dict())

    return _inner()


@bp.delete("/<string:code>/menu/<int:item_id>")
def delete_menu_item(code, item_id):
    @shop_admin_required(code)
    def _inner():
        shop = Shop.query.filter_by(code=code.upper()).first()
        item = MenuItem.query.filter_by(id=item_id, shop_id=shop.id).first()
        if not item:
            return jsonify({"error": "Item not found"}), 404
        db.session.delete(item)
        db.session.commit()
        return jsonify({"success": True})

    return _inner()
