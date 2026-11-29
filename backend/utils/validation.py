import re

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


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
