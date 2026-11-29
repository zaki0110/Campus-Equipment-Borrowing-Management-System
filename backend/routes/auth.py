from datetime import datetime, timezone

from flask import Blueprint, current_app, request, session

from backend.services.auth_service import (current_user, find_by_email,
                                            hash_password, public_user,
                                            verify_password)
from backend.services.store import next_id
from backend.utils.decorators import require_auth
from backend.utils.responses import fail, ok
from backend.utils.validation import validate_registration

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}
    data, error = validate_registration(payload)
    if error:
        return fail(error, 400)
    if find_by_email(data["email"]) is not None:
        return fail("An account with this email already exists.", 409)

    store = current_app.config["USER_STORE"]
    user = {
        "user_id": next_id(store.all(), "user_id", "USR"),
        "name": data["name"],
        "email": data["email"],
        "password_hash": hash_password(data["password"]),
        "role": "student",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    store.add(user)
    return ok("Account created.", status=201, user=public_user(user))


@bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    if not email or not password:
        return fail("Email and password are required.", 400)

    user = find_by_email(email)
    if user is None or not verify_password(user.get("password_hash", ""), password):
        return fail("Incorrect email or password.", 401)

    session.clear()
    session["user_id"] = user["user_id"]
    session.permanent = bool(payload.get("remember"))
    return ok("Signed in.", user=public_user(user))


@bp.post("/logout")
@require_auth
def logout():
    session.clear()
    return ok("Signed out.")


@bp.get("/me")
@require_auth
def me():
    return ok(user=public_user(current_user()))
