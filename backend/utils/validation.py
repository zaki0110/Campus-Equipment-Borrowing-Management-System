import re
from datetime import date

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

ROLES = {"student", "admin"}
EQUIPMENT_STATUSES = {"Available", "Borrowed", "Unavailable"}
BORROWING_STATUSES = {"Pending", "Approved", "Rejected", "Borrowed", "Returned"}
CONDITIONS = {"New", "Good", "Fair", "Poor"}


def validate_registration(payload):
    name = str(payload.get("name") or "").strip()
    email = str(payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    if len(name) < 2:
        return None, "Full name must be at least 2 characters."
    if not EMAIL_RE.match(email):
        return None, "Enter a valid email address."
    if not isinstance(password, str) or len(password) < 8:
        return None, "Password must be at least 8 characters."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return None, "Password must contain both letters and numbers."

    return {"name": name, "email": email, "password": password}, None


def text(value, limit=500):
    return str(value or "").strip()[:limit]


def integer(value):
    if isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def iso_date(value):
    value = text(value, 20)
    if not DATE_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def validate_category(payload):
    name = text(payload.get("name"), 120)
    if len(name) < 2:
        return None, "Category name must be at least 2 characters."
    return {"name": name, "description": text(payload.get("description"))}, None


def validate_equipment(payload, categories, current=None):
    name = text(payload.get("name"), 150)
    if len(name) < 2:
        return None, "Equipment name must be at least 2 characters."

    category_id = text(payload.get("category_id"), 40)
    if not any(c.get("category_id") == category_id for c in categories):
        return None, "Select a valid category."

    quantity = integer(payload.get("quantity"))
    available = integer(payload.get("available_quantity"))
    if quantity is None or quantity < 0:
        return None, "Total quantity must be a non-negative whole number."
    if available is None or available < 0:
        return None, "Available quantity must be a non-negative whole number."
    if available > quantity:
        return None, "Available quantity cannot exceed total quantity."

    if current is not None:
        on_loan = max(0, integer(current.get("quantity", 0)) or 0) - max(
            0, integer(current.get("available_quantity", 0)) or 0
        )
        if quantity < on_loan:
            return None, (
                f"Total quantity cannot be lower than the {on_loan} unit(s) currently on loan."
            )

    condition = text(payload.get("condition"), 40) or "Good"
    if condition not in CONDITIONS:
        return None, "Condition must be New, Good, Fair or Poor."

    status = text(payload.get("status"), 40) or "Available"
    if status not in EQUIPMENT_STATUSES:
        return None, "Invalid equipment status."

    return {
        "name": name,
        "description": text(payload.get("description")),
        "category_id": category_id,
        "quantity": quantity,
        "available_quantity": available,
        "condition": condition,
        "status": status,
        "image": text(payload.get("image"), 300),
    }, None


def validate_borrowing(payload, equipment):
    if equipment is None:
        return None, "Equipment not found."

    quantity = integer(payload.get("quantity"))
    if quantity is None or quantity < 1:
        return None, "Quantity must be at least 1."
    if quantity > int(equipment.get("available_quantity", 0)):
        return None, "Requested quantity exceeds available stock."
    if equipment.get("status") == "Unavailable":
        return None, "This equipment is currently unavailable."

    borrow_date = iso_date(payload.get("borrow_date"))
    return_date = iso_date(payload.get("return_date"))
    if borrow_date is None or return_date is None:
        return None, "Enter valid borrow and return dates (YYYY-MM-DD)."
    if return_date < borrow_date:
        return None, "Return date cannot be earlier than borrow date."

    return {
        "equipment_id": equipment["equipment_id"],
        "quantity": quantity,
        "borrow_date": borrow_date.isoformat(),
        "return_date": return_date.isoformat(),
        "purpose": text(payload.get("purpose")),
    }, None


def validate_user(payload, users, current=None, require_password=True):
    name = text(payload.get("name"), 120)
    if len(name) < 2:
        return None, "Full name must be at least 2 characters."

    email = str(payload.get("email") or "").strip().lower()
    if not EMAIL_RE.match(email):
        return None, "Enter a valid email address."
    if any(
        u.get("email", "").lower() == email
        and (current is None or u.get("user_id") != current.get("user_id"))
        for u in users
    ):
        return None, "An account with this email already exists."

    role = text(payload.get("role"), 20) or "student"
    if role not in ROLES:
        return None, "Role must be student or admin."

    password = payload.get("password") or ""
    if require_password or password:
        if not isinstance(password, str) or len(password) < 8:
            return None, "Password must be at least 8 characters."
        if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
            return None, "Password must contain both letters and numbers."

    data = {"name": name, "email": email, "role": role}
    if password:
        data["password"] = password
    return data, None
