import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

_TEMP_DIR = tempfile.TemporaryDirectory()
os.environ.setdefault("CAMPUSEQUIP_DATA_DIR", _TEMP_DIR.name)
os.environ.setdefault("CAMPUSEQUIP_SECRET_KEY", "test-vercel-secret")
os.environ["CAMPUSEQUIP_SEED_PASSWORD"] = "password123"

from backend.app import create_app
from backend.config import FRONTEND_DIR, Config, SEED_DATA_DIR
from backend.services.auth_service import verify_password


class VercelServicesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))

    def test_services_have_expected_roots_and_entrypoint(self):
        services = self.config["services"]
        self.assertEqual(services["frontend"]["root"], "frontend/")
        self.assertEqual(services["backend"]["root"], ".")
        self.assertEqual(services["backend"]["framework"], "flask")
        self.assertEqual(services["backend"]["entrypoint"], "backend.app:app")

    def test_api_rewrites_come_before_frontend_catch_all(self):
        rewrites = self.config["rewrites"]
        sources = [rule["source"] for rule in rewrites]
        self.assertEqual(sources[:2], ["/api", "/api/(.*)"])
        self.assertEqual(sources[-1], "/(.*)")
        self.assertEqual(rewrites[0]["destination"], {"service": "backend"})
        self.assertEqual(rewrites[1]["destination"], {"service": "backend"})
        self.assertEqual(rewrites[-1]["destination"], {"service": "frontend"})

    def test_frontend_service_serves_login_at_root(self):
        frontend = self.config["services"]["frontend"]
        self.assertIn(
            {"source": "/", "destination": "/login.html"},
            frontend.get("rewrites", []),
        )
        self.assertTrue((ROOT / "frontend" / "login.html").is_file())

    def test_backend_service_bundles_seed_data(self):
        backend = self.config["services"]["backend"]
        function = backend["functions"]["backend/app.py"]
        self.assertIn("backend/data/*.json", function["includeFiles"])

    def test_root_requirements_have_valid_dependency_specs(self):
        content = (ROOT / "requirements.txt").read_text(encoding="utf-8")
        backend_content = (ROOT / "backend" / "requirements.txt").read_text(encoding="utf-8")
        for manifest in (content, backend_content):
            self.assertIn("Flask==3.1.3", manifest)
            self.assertIn("python-dotenv==1.2.2", manifest)
            self.assertIn("Werkzeug==3.1.8", manifest)
        self.assertEqual(content, backend_content)

    def test_root_app_exports_flask_instance(self):
        from backend.app import app

        self.assertIsInstance(app, Flask)
        self.assertEqual(app.name, "backend.app")

    def test_root_app_serves_all_required_routes(self):
        from backend.app import app

        client = app.test_client()
        health = client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["status"], "ok")

        for path in (
            "/", "/login.html", "/register.html",
            "/campus-equipment-frontend.html", "/equipment-detail.html",
            "/borrowing-history.html", "/assets/css/styles.css",
            "/assets/js/config.js",
        ):
            with self.subTest(path=path):
                response = client.get(path)
                self.assertEqual(response.status_code, 200)
                response.close()

    def test_api_routes_keep_prefix_and_require_auth(self):
        from backend.app import app

        client = app.test_client()
        for path in (
            "/api/equipment", "/api/categories", "/api/borrowings",
            "/api/dashboard/stats", "/api/users", "/api/auth/me",
        ):
            with self.subTest(path=path):
                self.assertEqual(client.get(path).status_code, 401)

    def test_paths_resolve_from_repo_root(self):
        self.assertEqual(FRONTEND_DIR, ROOT / "frontend")
        self.assertEqual(SEED_DATA_DIR, ROOT / "backend" / "data")
        self.assertTrue(FRONTEND_DIR.is_dir())
        self.assertTrue(SEED_DATA_DIR.is_dir())

    def test_no_duplicate_api_entry_point(self):
        self.assertFalse((ROOT / "api").exists())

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

    def test_ephemeral_bootstrap_and_admin_override(self):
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
