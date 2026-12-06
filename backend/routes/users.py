from datetime import datetime, timezone

from flask import Blueprint, current_app, request

from backend.services.auth_service import current_user, hash_password, public_user
from backend.services.catalog import find_record
from backend.services.store import next_id
from backend.utils.decorators import require_admin, require_auth
from backend.utils.responses import fail, ok
from backend.utils.validation import validate_user

bp = Blueprint("users", __name__, url_prefix="/api/users")


def user_store():
    return current_app.config["USER_STORE"]


def borrowing_store():
    return current_app.config["BORROWING_STORE"]


def is_last_admin(user):
    if user.get("role") != "admin":
        return False
    return sum(1 for u in user_store().all() if u.get("role") == "admin") <= 1


@bp.get("")
@require_admin
def list_users():
    search = request.args.get("search", "").strip().lower()
    users = user_store().all()
    if search:
        users = [
            u for u in users
            if search in str(u.get("name", "")).lower()
            or search in str(u.get("email", "")).lower()
        ]
    return ok(users=[public_user(u) for u in users])


@bp.get("/<user_id>")
@require_auth
def get_user(user_id):
    viewer = current_user()
    if viewer.get("user_id") != user_id and viewer.get("role") != "admin":
        return fail("Administrator access required.", 403)

    user = find_record(user_store(), "user_id", user_id)
    if user is None:
        return fail("User not found.", 404)
    return ok(user=public_user(user))


@bp.post("")
@require_admin
def create_user():
    payload = request.get_json(silent=True) or {}
    data, error = validate_user(payload, user_store().all())
    if error:
        status = 409 if "already exists" in error else 400
        return fail(error, status)

    store = user_store()
    user = {
        "user_id": next_id(store.all(), "user_id", "USR"),
        "name": data["name"],
        "email": data["email"],
        "password_hash": hash_password(data["password"]),
        "role": data["role"],
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    store.add(user)
    return ok("User created.", status=201, user=public_user(user))


@bp.put("/<user_id>")
@require_admin
def update_user(user_id):
    store = user_store()
    user = find_record(store, "user_id", user_id)
    if user is None:
        return fail("User not found.", 404)

    payload = request.get_json(silent=True) or {}
    data, error = validate_user(payload, store.all(), current=user, require_password=False)
    if error:
        status = 409 if "already exists" in error else 400
        return fail(error, status)
    if user.get("role") == "admin" and data["role"] != "admin" and is_last_admin(user):
        return fail("The last administrator cannot be demoted.", 409)

    if "password" in data:
        user["password_hash"] = hash_password(data.pop("password"))
    user.update(data)
    store.save()
    return ok("User updated.", user=public_user(user))


@bp.delete("/<user_id>")
@require_admin
def delete_user(user_id):
    store = user_store()
    user = find_record(store, "user_id", user_id)
    if user is None:
        return fail("User not found.", 404)
    if current_user().get("user_id") == user_id:
        return fail("You cannot delete your own account.", 409)
    if is_last_admin(user):
        return fail("The last administrator account cannot be deleted.", 409)
    if any(b.get("user_id") == user_id for b in borrowing_store().all()):
        return fail("Cannot delete a user with borrowing records.", 409)

    store.remove(user)
    return ok("User deleted.")
