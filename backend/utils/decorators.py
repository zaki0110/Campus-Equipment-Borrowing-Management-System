from functools import wraps

from backend.services.auth_service import current_user
from backend.utils.responses import fail


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            return fail("Authentication required.", 401)
        return fn(*args, **kwargs)
    return wrapper


def require_admin(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()
        if user is None:
            return fail("Authentication required.", 401)
        if user.get("role") != "admin":
            return fail("Administrator access required.", 403)
        return fn(*args, **kwargs)
    return wrapper
