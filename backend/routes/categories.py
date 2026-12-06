from flask import Blueprint, current_app, request

from backend.services.catalog import find_record
from backend.services.store import next_id
from backend.utils.decorators import require_admin, require_auth
from backend.utils.responses import fail, ok
from backend.utils.validation import validate_category

bp = Blueprint("categories", __name__, url_prefix="/api/categories")


def category_store():
    return current_app.config["CATEGORY_STORE"]


@bp.get("")
@require_auth
def list_categories():
    return ok(categories=category_store().all())


@bp.get("/<category_id>")
@require_auth
def get_category(category_id):
    category = find_record(category_store(), "category_id", category_id)
    if category is None:
        return fail("Category not found.", 404)
    return ok(category=category)


@bp.post("")
@require_admin
def create_category():
    payload = request.get_json(silent=True) or {}
    data, error = validate_category(payload)
    if error:
        return fail(error, 400)

    store = category_store()
    category = {
        "category_id": next_id(store.all(), "category_id", "CAT"),
        "name": data["name"],
        "description": data["description"],
    }
    store.add(category)
    return ok("Category created.", status=201, category=category)


@bp.put("/<category_id>")
@require_admin
def update_category(category_id):
    category = find_record(category_store(), "category_id", category_id)
    if category is None:
        return fail("Category not found.", 404)

    payload = request.get_json(silent=True) or {}
    data, error = validate_category(payload)
    if error:
        return fail(error, 400)

    category.update(data)
    current_app.config["CATEGORY_STORE"].save()
    return ok("Category updated.", category=category)


@bp.delete("/<category_id>")
@require_admin
def delete_category(category_id):
    store = category_store()
    category = find_record(store, "category_id", category_id)
    if category is None:
        return fail("Category not found.", 404)

    used = any(
        item.get("category_id") == category_id
        for item in current_app.config["EQUIPMENT_STORE"].all()
    )
    if used:
        return fail("Cannot delete a category that still has equipment assigned to it.", 409)

    store.remove(category)
    return ok("Category deleted.")
