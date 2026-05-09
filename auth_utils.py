from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from models import User


def get_current_user():
    user_id = get_jwt_identity()
    if not user_id:
        return None
    return User.query.get(int(user_id))


def role_required(*allowed_roles):
    """Decorator that requires the user to have one of the allowed roles.
    Superuser always passes."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = get_current_user()
            if not user:
                return jsonify({"error": "User not found"}), 401
            if user.role == "superuser" or user.role in allowed_roles:
                return fn(*args, **kwargs)
            return jsonify({"error": "Forbidden"}), 403

        return wrapper

    return decorator


def shop_admin_required(shop_code: str):
    """Require admin of a specific shop, or superuser."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = get_current_user()
            if not user:
                return jsonify({"error": "User not found"}), 401
            required_role = f"{shop_code.lower()}_admin"
            if user.role == "superuser" or user.role == required_role:
                return fn(*args, **kwargs)
            return jsonify({"error": "Forbidden"}), 403

        return wrapper

    return decorator
