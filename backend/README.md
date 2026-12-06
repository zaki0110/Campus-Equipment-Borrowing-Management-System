# CampusEquip backend

Flask REST API with JSON-file persistence (no database).

- `app.py` — app factory, store setup, blueprint registration, static page serving.
- `config.py` — paths, session settings and secret key configuration.
- `routes/` — auth, categories, equipment, borrowings, users and dashboard stats.
- `services/` — password hashing, atomic JSON storage and catalog helpers.
- `utils/` — validation, response helpers and auth decorators.
- `data/seed.py` — initial sample data; the four JSON files are the live store.

Install with `python -m pip install -r requirements.txt` and run from the project
root with `python backend/app.py`. See the root README for the endpoint list and
business rules.
