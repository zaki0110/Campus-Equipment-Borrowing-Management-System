import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, jsonify, send_from_directory

from backend.config import DEV_SECRET, FRONTEND_DIR, Config
from backend.data.seed import (seed_borrowings, seed_categories, seed_equipment,
                               seed_users)
from backend.routes.auth import bp as auth_bp
from backend.routes.borrowings import bp as borrowings_bp
from backend.routes.categories import bp as categories_bp
from backend.routes.dashboard import bp as dashboard_bp
from backend.routes.equipment import bp as equipment_bp
from backend.routes.users import bp as users_bp
from backend.services.store import JsonStore


STORES = (
    ("USER_STORE", "USER_STORE_PATH", seed_users),
    ("CATEGORY_STORE", "CATEGORY_STORE_PATH", seed_categories),
    ("EQUIPMENT_STORE", "EQUIPMENT_STORE_PATH", seed_equipment),
    ("BORROWING_STORE", "BORROWING_STORE_PATH", seed_borrowings),
)


def create_app(config_object=Config):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_object)

    for store_key, path_key, seed in STORES:
        app.config[store_key] = JsonStore(app.config[path_key], seed=seed)

    if app.config["SECRET_KEY"] == DEV_SECRET:
        print(
            "Warning: using the development secret key. "
            "Set CAMPUSEQUIP_SECRET_KEY before deploying.",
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
