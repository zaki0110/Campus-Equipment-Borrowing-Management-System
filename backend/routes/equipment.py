from flask import Blueprint, current_app, request

from backend.services.catalog import find_record, sync_equipment_status
from backend.services.store import next_id
from backend.utils.decorators import require_admin, require_auth
from backend.utils.responses import fail, ok
from backend.utils.validation import validate_equipment

bp = Blueprint("equipment", __name__, url_prefix="/api/equipment")


def equipment_store():
    return current_app.config["EQUIPMENT_STORE"]


def category_store():
    return current_app.config["CATEGORY_STORE"]


@bp.get("")
@require_auth
def list_equipment():
    search = request.args.get("search", "").strip().lower()
    category_id = request.args.get("category_id", "").strip()
    status = request.args.get("status", "").strip().lower()

    items = equipment_store().all()
    if search:
        items = [
            item for item in items
            if search in str(item.get("name", "")).lower()
            or search in str(item.get("description", "")).lower()
        ]
    if category_id:
        items = [item for item in items if item.get("category_id") == category_id]
    if status:
        items = [item for item in items if str(item.get("status", "")).lower() == status]

    return ok(equipment=items)


@bp.get("/<equipment_id>")
@require_auth
def get_equipment(equipment_id):
    item = find_record(equipment_store(), "equipment_id", equipment_id)
    if item is None:
        return fail("Equipment not found.", 404)
    return ok(equipment=item)


@bp.post("")
@require_admin
def create_equipment():
    payload = request.get_json(silent=True) or {}
    data, error = validate_equipment(payload, category_store().all())
    if error:
        return fail(error, 400)

    store = equipment_store()
    item = {"equipment_id": next_id(store.all(), "equipment_id", "EQ")}
    item.update(data)
    sync_equipment_status(item)
    store.add(item)
    return ok("Equipment created.", status=201, equipment=item)


@bp.put("/<equipment_id>")
@require_admin
def update_equipment(equipment_id):
    store = equipment_store()
    item = find_record(store, "equipment_id", equipment_id)
    if item is None:
        return fail("Equipment not found.", 404)

    payload = request.get_json(silent=True) or {}
    data, error = validate_equipment(payload, category_store().all(), current=item)
    if error:
        return fail(error, 400)

    item.update(data)
    sync_equipment_status(item)
    store.save()
    return ok("Equipment updated.", equipment=item)


@bp.delete("/<equipment_id>")
@require_admin
def delete_equipment(equipment_id):
    store = equipment_store()
    item = find_record(store, "equipment_id", equipment_id)
    if item is None:
        return fail("Equipment not found.", 404)

    active = any(
        b.get("equipment_id") == equipment_id
        and b.get("status") in {"Pending", "Approved", "Borrowed"}
        for b in current_app.config["BORROWING_STORE"].all()
    )
    if active:
        return fail("Cannot delete equipment with pending or active borrowing records.", 409)

    store.remove(item)
    return ok("Equipment deleted.")
