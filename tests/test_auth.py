import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

_TEMP_DIR = tempfile.TemporaryDirectory()
os.environ["CAMPUSEQUIP_DATA_DIR"] = _TEMP_DIR.name
os.environ["CAMPUSEQUIP_SECRET_KEY"] = "test-secret-key"
os.environ["CAMPUSEQUIP_SEED_PASSWORD"] = "password123"

from backend.app import create_app, seed_users
from backend.services.auth_service import verify_password


class AuthApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.store = cls.app.config["USER_STORE"]

    def setUp(self):
        self.store.data = seed_users()
        self.store.save()
        self.client = self.app.test_client()

    def test_register_student_success(self):
        response = self.client.post("/api/auth/register", json={
            "name": "Alya Rahma",
            "email": "alya@university.ac.id",
            "password": "student123",
        })
        self.assertEqual(response.status_code, 201)
        user = response.get_json()["user"]
        self.assertEqual(user["role"], "student")
        self.assertEqual(user["email"], "alya@university.ac.id")
        self.assertNotIn("password_hash", user)
        stored = self.store.find_by("user_id", user["user_id"])
        self.assertNotEqual(stored["password_hash"], "student123")
        self.assertTrue(verify_password(stored["password_hash"], "student123"))

    def test_register_rejects_duplicate_email_case_insensitively(self):
        response = self.client.post("/api/auth/register", json={
            "name": "Other Admin",
            "email": "ADMIN@university.ac.id",
            "password": "student123",
        })
        self.assertEqual(response.status_code, 409)
        self.assertIn("error", response.get_json())

    def test_register_never_creates_admin(self):
        response = self.client.post("/api/auth/register", json={
            "name": "Sneaky User",
            "email": "sneaky@university.ac.id",
            "password": "student123",
            "role": "admin",
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["user"]["role"], "student")

    def test_register_validates_input(self):
        for payload in (
            {"name": "A", "email": "bad", "password": "short"},
            {"name": "Alya", "email": "alya@university.ac.id", "password": "onlyletters"},
        ):
            response = self.client.post("/api/auth/register", json=payload)
            self.assertEqual(response.status_code, 400)

    def test_login_success(self):
        response = self.client.post("/api/auth/login", json={
            "email": "john@university.ac.id",
            "password": "password123",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["user"]["role"], "student")

    def test_login_wrong_password(self):
        response = self.client.post("/api/auth/login", json={
            "email": "john@university.ac.id",
            "password": "wrongpassword",
        })
        self.assertEqual(response.status_code, 401)

    def test_login_missing_fields(self):
        response = self.client.post("/api/auth/login", json={"email": "john@university.ac.id"})
        self.assertEqual(response.status_code, 400)

    def test_me_requires_authentication(self):
        response = self.client.get("/api/auth/me")
        self.assertEqual(response.status_code, 401)

    def test_me_after_login(self):
        self.client.post("/api/auth/login", json={
            "email": "admin@university.ac.id",
            "password": "password123",
        })
        response = self.client.get("/api/auth/me")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["user"]["role"], "admin")

    def test_logout_clears_session(self):
        self.client.post("/api/auth/login", json={
            "email": "admin@university.ac.id",
            "password": "password123",
        })
        self.assertEqual(self.client.post("/api/auth/logout").status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_logout_requires_authentication(self):
        self.assertEqual(self.client.post("/api/auth/logout").status_code, 401)

    def test_static_pages_and_assets_are_served(self):
        for path in ("/", "/login.html", "/register.html",
                     "/campus-equipment-frontend.html", "/equipment-detail.html",
                     "/borrowing-history.html", "/assets/css/styles.css",
                     "/assets/js/login.js", "/assets/js/api.js",
                     "/assets/js/config.js", "/assets/js/dashboard.js"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                response.close()


if __name__ == "__main__":
    unittest.main()
