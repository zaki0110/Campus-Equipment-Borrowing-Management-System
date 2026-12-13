import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

_TEMP_DIR = tempfile.TemporaryDirectory()
os.environ.setdefault("CAMPUSEQUIP_DATA_DIR", _TEMP_DIR.name)
os.environ.setdefault("CAMPUSEQUIP_SECRET_KEY", "test-api-secret-key")
os.environ["CAMPUSEQUIP_SEED_PASSWORD"] = "password123"

from backend.app import create_app
from backend.data.seed import (seed_borrowings, seed_categories, seed_equipment,
                               seed_users)


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.user_store = cls.app.config["USER_STORE"]
        cls.category_store = cls.app.config["CATEGORY_STORE"]
        cls.equipment_store = cls.app.config["EQUIPMENT_STORE"]
        cls.borrowing_store = cls.app.config["BORROWING_STORE"]

    def setUp(self):
        for store, seed in (
            (self.user_store, seed_users),
            (self.category_store, seed_categories),
            (self.equipment_store, seed_equipment),
            (self.borrowing_store, seed_borrowings),
        ):
            store.data = seed()
            store.save()
        self.client = self.app.test_client()

    def login(self, email="admin@university.ac.id"):
        response = self.client.post("/api/auth/login", json={
            "email": email, "password": "password123",
        })
        self.assertEqual(response.status_code, 200)
        return response

    def use_single_equipment(self, quantity=2):
        self.equipment_store.data = [{
            "equipment_id": "EQTEST",
            "name": "Test Projector",
            "description": "A projector used by the tests.",
            "category_id": "CAT001",
            "quantity": quantity,
            "available_quantity": quantity,
            "condition": "Good",
            "status": "Available",
            "image": "📦",
        }]
        self.equipment_store.save()
        self.borrowing_store.data = []
        self.borrowing_store.save()

    def create_request(self, quantity=1, user_id="USR0002"):
        return self.client.post("/api/borrowings", json={
            "equipment_id": "EQTEST",
            "quantity": quantity,
            "borrow_date": "2026-12-01",
            "return_date": "2026-12-05",
            "purpose": "Assignment work",
            "user_id": user_id,
        })

    def test_unauthenticated_requests_are_rejected(self):
        for path in ("/api/equipment", "/api/categories", "/api/borrowings",
                     "/api/dashboard/stats", "/api/users"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 401)

    def test_student_cannot_reach_admin_endpoints(self):
        self.login("john@university.ac.id")
        self.assertEqual(self.client.post("/api/categories", json={"name": "Nope"}).status_code, 403)
        self.assertEqual(self.client.post("/api/equipment", json={"name": "Nope"}).status_code, 403)
        self.assertEqual(self.client.get("/api/users").status_code, 403)
        self.assertEqual(
            self.client.put("/api/borrowings/BRW001/approve", json={}).status_code, 403
        )

    def test_category_crud_and_delete_guard(self):
        self.login()
        self.assertEqual(len(self.client.get("/api/categories").get_json()["categories"]), 5)

        created = self.client.post("/api/categories", json={
            "name": "New Category", "description": "Temporary",
        })
        self.assertEqual(created.status_code, 201)
        category_id = created.get_json()["category"]["category_id"]

        updated = self.client.put("/api/categories/" + category_id, json={
            "name": "Renamed Category", "description": "Updated",
        })
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["category"]["name"], "Renamed Category")

        self.assertEqual(self.client.delete("/api/categories/CAT001").status_code, 409)
        self.assertEqual(self.client.delete("/api/categories/" + category_id).status_code, 200)
        self.assertEqual(self.client.get("/api/categories/" + category_id).status_code, 404)

    def test_equipment_crud_search_and_filter(self):
        self.login()
        response = self.client.get("/api/equipment")
        self.assertEqual(len(response.get_json()["equipment"]), 11)
        self.assertEqual(
            len(self.client.get("/api/equipment?search=epson").get_json()["equipment"]), 1
        )
        self.assertEqual(
            len(self.client.get("/api/equipment?category_id=CAT003").get_json()["equipment"]), 2
        )
        self.assertEqual(
            len(self.client.get("/api/equipment?status=Unavailable").get_json()["equipment"]), 1
        )

        created = self.client.post("/api/equipment", json={
            "name": "Test Equipment", "description": "For tests", "category_id": "CAT001",
            "quantity": 3, "available_quantity": 3, "condition": "Good",
            "status": "Available", "image": "📦",
        })
        self.assertEqual(created.status_code, 201)
        equipment_id = created.get_json()["equipment"]["equipment_id"]

        bad = self.client.put("/api/equipment/" + equipment_id, json={
            "name": "Test Equipment", "category_id": "CAT001",
            "quantity": 1, "available_quantity": 4, "condition": "Good",
            "status": "Available",
        })
        self.assertEqual(bad.status_code, 400)

        updated = self.client.put("/api/equipment/" + equipment_id, json={
            "name": "Updated Equipment", "category_id": "CAT001",
            "quantity": 3, "available_quantity": 0, "condition": "Good",
            "status": "Available",
        })
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["equipment"]["status"], "Borrowed")

        self.assertEqual(self.client.delete("/api/equipment/" + equipment_id).status_code, 200)

    def test_user_crud_and_delete_guard(self):
        self.login()
        self.assertEqual(len(self.client.get("/api/users").get_json()["users"]), 3)
        self.assertEqual(
            len(self.client.get("/api/users?search=sarah").get_json()["users"]), 1
        )

        created = self.client.post("/api/users", json={
            "name": "New Student", "email": "new@university.ac.id",
            "password": "student123", "role": "student",
        })
        self.assertEqual(created.status_code, 201)
        user_id = created.get_json()["user"]["user_id"]
        self.assertNotIn("password_hash", created.get_json()["user"])

        duplicate = self.client.post("/api/users", json={
            "name": "Other", "email": "NEW@university.ac.id",
            "password": "student123", "role": "student",
        })
        self.assertEqual(duplicate.status_code, 409)

        updated = self.client.put("/api/users/" + user_id, json={
            "name": "Renamed Student", "email": "new@university.ac.id", "role": "student",
        })
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["user"]["name"], "Renamed Student")

        self.assertEqual(self.client.delete("/api/users/USR0002").status_code, 409)
        self.assertEqual(self.client.delete("/api/users/" + user_id).status_code, 200)

    def test_borrowing_request_validation_and_student_isolation(self):
        self.use_single_equipment()
        self.login("john@university.ac.id")

        created = self.create_request()
        self.assertEqual(created.status_code, 201)
        borrowing_id = created.get_json()["borrowing"]["borrowing_id"]
        self.assertEqual(created.get_json()["borrowing"]["status"], "Pending")

        self.assertEqual(self.create_request(quantity=3).status_code, 400)
        invalid = self.client.post("/api/borrowings", json={
            "equipment_id": "EQTEST", "quantity": 1,
            "borrow_date": "2026-12-05", "return_date": "2026-12-01",
            "purpose": "Bad dates",
        })
        self.assertEqual(invalid.status_code, 400)

        self.login("sarah@university.ac.id")
        self.assertEqual(self.client.get("/api/borrowings").get_json()["borrowings"], [])
        self.assertEqual(self.client.get("/api/borrowings/" + borrowing_id).status_code, 403)
        self.assertEqual(self.client.delete("/api/borrowings/" + borrowing_id).status_code, 403)

    def test_borrowing_lifecycle_and_stock_consistency(self):
        self.use_single_equipment()
        self.login()

        first = self.create_request(quantity=2).get_json()["borrowing"]["borrowing_id"]
        second = self.create_request(quantity=1).get_json()["borrowing"]["borrowing_id"]

        self.assertEqual(self.client.put(f"/api/borrowings/{first}/approve", json={}).status_code, 200)
        self.assertEqual(self.equipment_store.find_by("equipment_id", "EQTEST")["available_quantity"], 2)
        self.assertEqual(self.client.put(f"/api/borrowings/{first}/approve", json={}).status_code, 409)

        self.assertEqual(self.client.put(f"/api/borrowings/{second}/reject", json={}).status_code, 200)
        self.assertEqual(self.equipment_store.find_by("equipment_id", "EQTEST")["available_quantity"], 2)

        borrowed = self.client.put(f"/api/borrowings/{first}/borrow", json={})
        self.assertEqual(borrowed.status_code, 200)
        item = self.equipment_store.find_by("equipment_id", "EQTEST")
        self.assertEqual(item["available_quantity"], 0)
        self.assertEqual(item["status"], "Borrowed")

        self.assertEqual(self.create_request(quantity=1).status_code, 400)

        returned = self.client.put(f"/api/borrowings/{first}/return", json={})
        self.assertEqual(returned.status_code, 200)
        self.assertIsNotNone(returned.get_json()["borrowing"]["actual_return_date"])
        item = self.equipment_store.find_by("equipment_id", "EQTEST")
        self.assertEqual(item["available_quantity"], 2)
        self.assertEqual(item["status"], "Available")
        self.assertEqual(self.client.put(f"/api/borrowings/{first}/return", json={}).status_code, 409)

        stats = self.client.get("/api/dashboard/stats").get_json()["stats"]
        self.assertEqual(stats["total_equipment"], 1)
        self.assertEqual(stats["available_units"], 2)
        self.assertEqual(stats["active_borrowings"], 0)
        self.assertEqual(stats["pending_requests"], 0)
        self.assertEqual(stats["total_students"], 2)

    def test_student_can_cancel_own_pending_request(self):
        self.use_single_equipment()
        self.login("john@university.ac.id")
        borrowing_id = self.create_request().get_json()["borrowing"]["borrowing_id"]
        self.assertEqual(self.client.delete("/api/borrowings/" + borrowing_id).status_code, 200)
        self.assertEqual(self.client.get("/api/borrowings/" + borrowing_id).status_code, 404)

    def test_dashboard_stats_are_scoped_by_role(self):
        self.login()
        admin_stats = self.client.get("/api/dashboard/stats").get_json()["stats"]
        self.assertEqual(admin_stats["scope"], "all")
        self.assertEqual(admin_stats["total_equipment"], 11)
        self.assertGreater(admin_stats["pending_requests"], 0)

        self.login("john@university.ac.id")
        student_stats = self.client.get("/api/dashboard/stats").get_json()["stats"]
        self.assertEqual(student_stats["scope"], "own")
        self.assertEqual(student_stats["total_students"], 2)
        self.assertLessEqual(
            student_stats["pending_requests"], admin_stats["pending_requests"]
        )


if __name__ == "__main__":
    unittest.main()
