import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

_TEMP_DIR = tempfile.TemporaryDirectory()
os.environ.setdefault("CAMPUSEQUIP_DATA_DIR", _TEMP_DIR.name)
os.environ.setdefault("CAMPUSEQUIP_SECRET_KEY", "test-vercel-secret")

from backend.app import create_app
from backend.config import FRONTEND_DIR, Config, SEED_DATA_DIR
from backend.services.auth_service import verify_password


class VercelConfigTests(unittest.TestCase):
    def test_vercel_json_bundles_frontend(self):
        config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
        function = config["functions"]["app.py"]
        self.assertIn("frontend", function["includeFiles"])

    def test_root_entrypoint_serves_all_app_routes(self):
        from app import app

        client = app.test_client()
        health = client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["status"], "ok")

        for path in (
            "/", "/login.html", "/register.html",
            "/campus-equipment-frontend.html",
            "/assets/css/styles.css", "/assets/js/config.js",
        ):
            with self.subTest(path=path):
                response = client.get(path)
                self.assertEqual(response.status_code, 200)
                response.close()

    def test_frontend_dir_resolves_to_repo_frontend(self):
        self.assertEqual(FRONTEND_DIR, ROOT / "frontend")
        self.assertTrue(FRONTEND_DIR.is_dir())
        self.assertTrue((FRONTEND_DIR / "login.html").is_file())

    def test_no_duplicate_api_entry_point(self):
        self.assertFalse((ROOT / "api").exists())
        self.assertFalse((ROOT / "api" / "index.py").exists())

    def test_no_hardcoded_localhost_outside_config(self):
        javascript = ROOT / "frontend" / "assets" / "js"
        for path in javascript.glob("*.js"):
            if path.name == "config.js":
                continue
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("127.0.0.1", source, path.name)
            self.assertNotIn("localhost", source, path.name)

    def test_pages_load_config_before_api(self):
        pages = (
            "login.html", "register.html", "campus-equipment-frontend.html",
            "equipment-detail.html", "borrowing-history.html",
        )
        for name in pages:
            source = (ROOT / "frontend" / name).read_text(encoding="utf-8")
            self.assertLess(source.index("config.js"), source.index("api.js"), name)

    def test_ephemeral_bootstrap_copies_seeds_and_overrides_admin(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary)
            with patch.dict(os.environ, {"CAMPUSEQUIP_ADMIN_PASSWORD": "newadminpass"}), \
                patch.object(Config, "EPHEMERAL", True), \
                patch.object(Config, "SEED_DATA_DIR", SEED_DATA_DIR), \
                patch.object(Config, "ADMIN_PASSWORD", "newadminpass"), \
                patch.object(Config, "USER_STORE_PATH", target / "users.json"), \
                patch.object(Config, "CATEGORY_STORE_PATH", target / "categories.json"), \
                patch.object(Config, "EQUIPMENT_STORE_PATH", target / "equipment.json"), \
                patch.object(Config, "BORROWING_STORE_PATH", target / "borrowings.json"):
                app = create_app(Config)

            response = app.test_client().get("/api/health")
            self.assertEqual(response.get_json()["persistence"], "ephemeral")
            for name in ("users.json", "categories.json", "equipment.json", "borrowings.json"):
                self.assertTrue((target / name).exists(), name)

            users = json.loads((target / "users.json").read_text(encoding="utf-8"))
            admin = next(user for user in users if user.get("role") == "admin")
            self.assertTrue(verify_password(admin["password_hash"], "newadminpass"))
            self.assertFalse(verify_password(admin["password_hash"], "password123"))
