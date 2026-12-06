from datetime import datetime, timezone

from flask import Blueprint, current_app, request

from backend.services.auth_service import current_user
from backend.services.catalog import find_record, sync_equipment_status
from backend.services.store import next_id
from backend.utils.decorators import require_admin, require_auth
from backend.utils.responses import fail, ok
from backend.utils.validation import validate_borrowing

bp = Blueprint("borrowings", __name__, url_prefix="/api/borrowings")


def borrowing_store():
    return current_app.config["BORROWING_STORE"]


def equipment_store():
    return current_app.config["EQUIPMENT_STORE"]


def user_store():
    return current_app.config["USER_STORE"]


def visible_records():
    viewer = current_user()
    records = borrowing_store().all()
    if viewer.get("role") != "admin":
        records = [b for b in records if b.get("user_id") == viewer.get("user_id")]
    return records


def get_visible(borrowing_id):
    record = find_record(borrowing_store(), "borrowing_id", borrowing_id)
    if record is None:
        return None, fail("Borrowing record not found.", 404)
    viewer = current_user()
    if viewer.get("role") != "admin" and record.get("user_id") != viewer.get("user_id"):
        return None, fail("You can only view your own borrowing records.", 403)
    return record, None


@bp.get("")
@require_auth
def list_borrowings():
    records = visible_records()
    status = request.args.get("status", "").strip().lower()
    if status:
        records = [b for b in records if str(b.get("status", "")).lower() == status]
    return ok(borrowings=records)


@bp.get("/<borrowing_id>")
@require_auth
def get_borrowing(borrowing_id):
    record, error = get_visible(borrowing_id)
    if error:
        return error
    return ok(borrowing=record)


@bp.post("")
@require_auth
def create_borrowing():
    payload = request.get_json(silent=True) or {}
    viewer = current_user()
    user_id = viewer["user_id"]

    if viewer.get("role") == "admin" and payload.get("user_id"):
        user_id = str(payload["user_id"])
        if find_record(user_store(), "user_id", user_id) is None:
            return fail("The selected user does not exist.", 400)

    equipment = find_record(
        equipment_store(), "equipment_id", str(payload.get("equipment_id") or "")
    )
    data, error = validate_borrowing(payload, equipment)
    if error:
        return fail(error, 400)

    store = borrowing_store()
    record = {
        "borrowing_id": next_id(store.all(), "borrowing_id", "BRW"),
        "user_id": user_id,
        **data,
        "actual_return_date": None,
        "status": "Pending",
    }
    store.add(record)
    return ok("Borrowing request submitted.", status=201, borrowing=record)


@bp.put("/<borrowing_id>/approve")
@require_admin
def approve_borrowing(borrowing_id):
    store = borrowing_store()
    record = find_record(store, "borrowing_id", borrowing_id)
    if record is None:
        return fail("Borrowing record not found.", 404)
    if record.get("status") != "Pending":
        return fail("Only pending requests can be approved.", 409)

    equipment = find_record(equipment_store(), "equipment_id", record.get("equipment_id"))
    if equipment is None or equipment.get("status") == "Unavailable":
        return fail("The requested equipment is not available.", 409)
    if int(equipment.get("available_quantity", 0)) < int(record.get("quantity", 0)):
        return fail("Not enough available stock to approve this request.", 409)

    record["status"] = "Approved"
    store.save()
    return ok("Request approved.", borrowing=record)


@bp.put("/<borrowing_id>/reject")
@require_admin
def reject_borrowing(borrowing_id):
    store = borrowing_store()
    record = find_record(store, "borrowing_id", borrowing_id)
    if record is None:
        return fail("Borrowing record not found.", 404)
    if record.get("status") != "Pending":
        return fail("Only pending requests can be rejected.", 409)

    record["status"] = "Rejected"
    store.save()
    return ok("Request rejected.", borrowing=record)


@bp.put("/<borrowing_id>/borrow")
@require_admin
def borrow_equipment(borrowing_id):
    store = borrowing_store()
    record = find_record(store, "borrowing_id", borrowing_id)
    if record is None:
        return fail("Borrowing record not found.", 404)
    if record.get("status") != "Approved":
        return fail("Only approved requests can be handed over.", 409)

    equipment = find_record(equipment_store(), "equipment_id", record.get("equipment_id"))
    if equipment is None or equipment.get("status") == "Unavailable":
        return fail("The requested equipment is not available.", 409)
    quantity = int(record.get("quantity", 0))
    if int(equipment.get("available_quantity", 0)) < quantity:
        return fail("Not enough available stock to hand over this equipment.", 409)

    equipment["available_quantity"] = int(equipment["available_quantity"]) - quantity
    sync_equipment_status(equipment)
    equipment_store().save()

    record["status"] = "Borrowed"
    store.save()
    return ok("Equipment handed over.", borrowing=record, equipment=equipment)


@bp.put("/<borrowing_id>/return")
@require_admin
def return_equipment(borrowing_id):
    store = borrowing_store()
    record = find_record(store, "borrowing_id", borrowing_id)
    if record is None:
        return fail("Borrowing record not found.", 404)
    if record.get("status") != "Borrowed":
        return fail("Only borrowed equipment can be returned.", 409)

    equipment = find_record(equipment_store(), "equipment_id", record.get("equipment_id"))
    if equipment is not None:
        quantity = int(record.get("quantity", 0))
        equipment["available_quantity"] = min(
            int(equipment.get("quantity", 0)),
            int(equipment.get("available_quantity", 0)) + quantity,
        )
        sync_equipment_status(equipment)
        equipment_store().save()

    record["status"] = "Returned"
    record["actual_return_date"] = datetime.now(timezone.utc).date().isoformat()
    store.save()
    return ok("Equipment returned.", borrowing=record, equipment=equipment)


@bp.delete("/<borrowing_id>")
@require_auth
def delete_borrowing(borrowing_id):
    store = borrowing_store()
    record = find_record(store, "borrowing_id", borrowing_id)
    if record is None:
        return fail("Borrowing record not found.", 404)

    viewer = current_user()
    if viewer.get("role") != "admin":
        if (
            record.get("user_id") != viewer.get("user_id")
            or record.get("status") != "Pending"
        ):
            return fail("You can only delete your own pending requests.", 403)
    elif record.get("status") == "Borrowed":
        return fail("Record a return before deleting a borrowed record.", 409)

    store.remove(record)
    return ok("Borrowing record deleted.")
