from flask import Blueprint, current_app

from backend.services.auth_service import current_user
from backend.utils.decorators import require_auth
from backend.utils.responses import ok

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")

ACTIVE_STATUSES = {"Approved", "Borrowed"}


@bp.get("/stats")
@require_auth
def stats():
    viewer = current_user()
    is_admin = viewer.get("role") == "admin"

    equipment = current_app.config["EQUIPMENT_STORE"].all()
    users = current_app.config["USER_STORE"].all()
    borrowings = current_app.config["BORROWING_STORE"].all()
    own = [b for b in borrowings if b.get("user_id") == viewer.get("user_id")]
    scope = borrowings if is_admin else own

    return ok(stats={
        "total_equipment": len(equipment),
        "total_units": sum(int(e.get("quantity", 0) or 0) for e in equipment),
        "available_units": sum(
            int(e.get("available_quantity", 0) or 0) for e in equipment
        ),
        "active_borrowings": sum(
            1 for b in scope if b.get("status") in ACTIVE_STATUSES
        ),
        "pending_requests": sum(1 for b in scope if b.get("status") == "Pending"),
        "total_students": sum(1 for u in users if u.get("role") == "student"),
        "my_active_borrowings": sum(
            1 for b in own if b.get("status") in ACTIVE_STATUSES
        ),
        "my_pending_requests": sum(1 for b in own if b.get("status") == "Pending"),
        "scope": "all" if is_admin else "own",
    })
