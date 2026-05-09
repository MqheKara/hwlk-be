from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
import bcrypt

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40))
    address = db.Column(db.String(255))
    # Roles: customer, rb_admin, hw_admin, superuser
    role = db.Column(db.String(40), nullable=False, default="customer")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    orders = db.relationship("Order", backref="user", lazy=True)
    bookings = db.relationship("Booking", backref="user", lazy=True)

    def set_password(self, password: str):
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "phone": self.phone,
            "address": self.address,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Shop(db.Model):
    __tablename__ = "shops"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)  # 'RB' or 'HW'
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    max_party_size = db.Column(db.Integer, default=6)

    sub_shops = db.relationship("SubShop", backref="shop", lazy=True)
    menu_items = db.relationship("MenuItem", backref="shop", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "description": self.description,
            "location": self.location,
            "max_party_size": self.max_party_size,
            "sub_shops": [s.to_dict() for s in self.sub_shops],
        }


class SubShop(db.Model):
    __tablename__ = "sub_shops"

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey("shops.id"), nullable=False)
    code = db.Column(db.String(40), nullable=False)  # sushi, beauty, bakery
    name = db.Column(db.String(120), nullable=False)
    tagline = db.Column(db.String(255))
    description = db.Column(db.Text)
    theme = db.Column(db.String(40))  # used by frontend to pick visual theme

    menu_items = db.relationship("MenuItem", backref="sub_shop", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "shop_id": self.shop_id,
            "code": self.code,
            "name": self.name,
            "tagline": self.tagline,
            "description": self.description,
            "theme": self.theme,
        }


class MenuItem(db.Model):
    __tablename__ = "menu_items"

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey("shops.id"), nullable=False)
    sub_shop_id = db.Column(db.Integer, db.ForeignKey("sub_shops.id"), nullable=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(80))
    image_url = db.Column(db.String(500))
    available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "shop_id": self.shop_id,
            "sub_shop_id": self.sub_shop_id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "category": self.category,
            "image_url": self.image_url,
            "available": self.available,
        }


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    shop_id = db.Column(db.Integer, db.ForeignKey("shops.id"), nullable=False)
    sub_shop_id = db.Column(db.Integer, db.ForeignKey("sub_shops.id"), nullable=True)
    order_type = db.Column(db.String(20), nullable=False)  # pickup, delivery
    delivery_address = db.Column(db.String(255))
    payment_method = db.Column(db.String(40), nullable=False)  # cash, mock_card, ecocash
    status = db.Column(db.String(40), default="pending")
    total = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship(
        "OrderItem", backref="order", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self, include_user=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "shop_id": self.shop_id,
            "sub_shop_id": self.sub_shop_id,
            "order_type": self.order_type,
            "delivery_address": self.delivery_address,
            "payment_method": self.payment_method,
            "status": self.status,
            "total": self.total,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "items": [i.to_dict() for i in self.items],
        }
        if include_user and self.user:
            data["user"] = {
                "id": self.user.id,
                "name": self.user.name,
                "email": self.user.email,
                "phone": self.user.phone,
            }
        return data


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    item_name = db.Column(db.String(120))  # snapshot at time of order

    menu_item = db.relationship("MenuItem")

    def to_dict(self):
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "item_name": self.item_name,
        }


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    shop_id = db.Column(db.Integer, db.ForeignKey("shops.id"), nullable=False)
    booking_type = db.Column(db.String(20), default="table")  # 'table' or 'event'
    party_size = db.Column(db.Integer, nullable=False)
    booking_date = db.Column(db.DateTime, nullable=False)
    duration_hours = db.Column(db.Float, default=2.0)
    table_type = db.Column(db.String(40), default="indoor")  # indoor, outdoor, pool
    status = db.Column(db.String(40), default="pending")
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, include_user=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "shop_id": self.shop_id,
            "booking_type": self.booking_type,
            "party_size": self.party_size,
            "booking_date": self.booking_date.isoformat() if self.booking_date else None,
            "duration_hours": self.duration_hours,
            "table_type": self.table_type,
            "status": self.status,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_user and self.user:
            data["user"] = {
                "id": self.user.id,
                "name": self.user.name,
                "email": self.user.email,
                "phone": self.user.phone,
            }
        return data
