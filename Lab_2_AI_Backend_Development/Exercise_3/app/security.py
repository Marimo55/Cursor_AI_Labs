from functools import wraps

from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.errors import ForbiddenError, UnauthorizedError
from app.models import User


def require_auth(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)

    return wrapper


def current_user():
    identity = get_jwt_identity()
    if not identity:
        raise UnauthorizedError()
    try:
        user_id = int(identity)
    except (TypeError, ValueError) as exc:
        raise UnauthorizedError("Invalid user") from exc
    user = User.query.get(user_id)
    if not user:
        raise UnauthorizedError("Invalid user")
    return user


def require_roles(*roles):
    def deco(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            user = current_user()
            if user.role not in roles:
                raise ForbiddenError()
            return fn(*args, **kwargs)

        return wrapper

    return deco


def enforce_https_in_production():
    from flask import current_app

    if current_app.config.get("ENV") != "production":
        return

    is_https = request.is_secure or request.headers.get("X-Forwarded-Proto", "").lower() == "https"
    if not is_https:
        raise ForbiddenError("HTTPS is required in production")
