import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env from project root
load_dotenv(BASE_DIR / ".env")

FRONTEND_DIR = BASE_DIR / "frontend"
DEV_SECRET = "campusequip-dev-only-secret-change-me"

SEED_DATA_DIR = BASE_DIR / "backend" / "data"
IS_VERCEL = os.environ.get("VERCEL") == "1" or bool(os.environ.get("VERCEL_ENV"))
EPHEMERAL = IS_VERCEL

DATA_DIR = Path(
    os.environ.get("CAMPUSEQUIP_DATA_DIR")
    or (Path("/tmp/campusequip-data") if IS_VERCEL else SEED_DATA_DIR)
)


class Config:
    SECRET_KEY = os.environ.get("CAMPUSEQUIP_SECRET_KEY") or (
        None if IS_VERCEL else DEV_SECRET
    )
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = IS_VERCEL
    SESSION_COOKIE_SAMESITE = "Lax"

    EPHEMERAL = EPHEMERAL
    SEED_DATA_DIR = SEED_DATA_DIR
    ADMIN_PASSWORD = os.environ.get("CAMPUSEQUIP_ADMIN_PASSWORD") or ""

    USER_STORE_PATH = DATA_DIR / "users.json"
    CATEGORY_STORE_PATH = DATA_DIR / "categories.json"
    EQUIPMENT_STORE_PATH = DATA_DIR / "equipment.json"
    BORROWING_STORE_PATH = DATA_DIR / "borrowings.json"