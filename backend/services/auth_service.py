from flask import current_app, session
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password_hash, password):
    return check_password_hash(password_hash or "", password)


def public_user(user):
    if not user:
        return None
    return {
        "user_id": user["user_id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "created_at": user.get("created_at"),
    }


def find_by_email(email):
    store = current_app.config["USER_STORE"]
    return next((u for u in store.all() if str(u.get("email", "")).lower() == email.lower()), None)


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return current_app.config["USER_STORE"].find_by("user_id", user_id)
