import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = Path(os.environ.get("CAMPUSEQUIP_DATA_DIR") or (BASE_DIR / "backend" / "data"))
DEV_SECRET = "campusequip-dev-only-secret-change-me"


class Config:
    SECRET_KEY = os.environ.get("CAMPUSEQUIP_SECRET_KEY") or DEV_SECRET
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    USER_STORE_PATH = DATA_DIR / "users.json"
    CATEGORY_STORE_PATH = DATA_DIR / "categories.json"
    EQUIPMENT_STORE_PATH = DATA_DIR / "equipment.json"
    BORROWING_STORE_PATH = DATA_DIR / "borrowings.json"
