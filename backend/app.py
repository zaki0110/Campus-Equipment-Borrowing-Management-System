import sys
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, jsonify, request, send_from_directory

from backend.config import DEV_SECRET, FRONTEND_DIR, Config
from backend.routes.auth import bp as auth_bp
from backend.services.auth_service import hash_password
from backend.services.store import JsonStore


def seed_users():
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return [
        {
            "user_id": "USR0001",
            "name": "Admin Campus",
            "email": "admin@university.ac.id",
            "password_hash": hash_password("password123"),
            "role": "admin",
            "created_at": now,
        },
        {
            "user_id": "USR0002",
            "name": "John Doe",
            "email": "john@university.ac.id",
            "password_hash": hash_password("password123"),
            "role": "student",
            "created_at": now,
        },
    ]


def create_app(config_object=Config):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_object)
    app.config["USER_STORE"] = JsonStore(app.config["USER_STORE_PATH"], seed=seed_users)

    if app.config["SECRET_KEY"] == DEV_SECRET:
        print(
            "Warning: using the development secret key. "
            "Set CAMPUSEQUIP_SECRET_KEY before deploying.",
            file=sys.stderr,
        )

    app.register_blueprint(auth_bp)

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method not allowed."}), 405

    @app.route("/")
    def home():
        return send_from_directory(FRONTEND_DIR, "login.html")

    @app.route("/<path:filename>")
    def frontend_file(filename):
        if filename.startswith("api/"):
            return jsonify({"error": "Resource not found."}), 404
        return send_from_directory(FRONTEND_DIR, filename)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
