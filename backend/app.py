import json
import os
import shutil
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, jsonify, send_from_directory

from backend.config import FRONTEND_DIR, USING_GENERATED_SECRET, Config
from backend.data.seed import (seed_borrowings, seed_categories, seed_equipment,
                               seed_users)
from backend.routes.auth import bp as auth_bp
from backend.routes.borrowings import bp as borrowings_bp
from backend.routes.categories import bp as categories_bp
from backend.routes.dashboard import bp as dashboard_bp
from backend.routes.equipment import bp as equipment_bp
from backend.routes.users import bp as users_bp
from backend.services.auth_service import hash_password
from backend.services.store import JsonStore

STORE_FILES = ("users.json", "categories.json", "equipment.json", "borrowings.json")

STORES = (
    ("USER_STORE", "USER_STORE_PATH", seed_users),
    ("CATEGORY_STORE", "CATEGORY_STORE_PATH", seed_categories),
    ("EQUIPMENT_STORE", "EQUIPMENT_STORE_PATH", seed_equipment),
    ("BORROWING_STORE", "BORROWING_STORE_PATH", seed_borrowings),
)


def bootstrap_ephemeral_data(app):
    if not app.config.get("EPHEMERAL"):
        return

    target_dir = Path(app.config["USER_STORE_PATH"]).parent
    source_dir = Path(app.config["SEED_DATA_DIR"])
    target_dir.mkdir(parents=True, exist_ok=True)

    for name in STORE_FILES:
        source = source_dir / name
        destination = target_dir / name
        if not destination.exists() and source.exists():
            shutil.copyfile(source, destination)

    password = app.config.get("ADMIN_PASSWORD")
    users_path = target_dir / "users.json"
    if not password or not users_path.exists():
        return

    with users_path.open("r", encoding="utf-8") as handle:
        users = json.load(handle)
    for user in users:
        if user.get("role") == "admin":
            user["password_hash"] = hash_password(password)

    temporary = users_path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(users, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    os.replace(temporary, users_path)


def create_app(config_object=Config):
    secret = getattr(config_object, "SECRET_KEY", None)
    if not secret:
        raise RuntimeError("CAMPUSEQUIP_SECRET_KEY must be set on Vercel")

    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_object)
    bootstrap_ephemeral_data(app)

    for store_key, path_key, seed in STORES:
        app.config[store_key] = JsonStore(app.config[path_key], seed=seed)

    if app.config.get("EPHEMERAL"):
        print(
            "Warning: Vercel storage is ephemeral. JSON changes live only for this "
            "function instance and are not permanently saved.",
            file=sys.stderr,
        )

    if USING_GENERATED_SECRET:
        print(
            "Warning: using a generated secret key. Sessions will be invalidated "
            "when the process restarts. Set CAMPUSEQUIP_SECRET_KEY to keep sessions.",
            file=sys.stderr,
        )

    for blueprint in (
        auth_bp,
        categories_bp,
        equipment_bp,
        borrowings_bp,
        users_bp,
        dashboard_bp,
    ):
        app.register_blueprint(blueprint)

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "persistence": "ephemeral" if app.config.get("EPHEMERAL") else "local",
        })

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


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "false").strip().lower()
        in {"1", "true", "yes", "on"},
    )
