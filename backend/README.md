# CampusEquip backend

Flask REST API with JSON-file persistence (no database).

- `app.py` — app factory, ephemeral data bootstrap on Vercel, health route, static page serving.
- `config.py` — paths, session settings, secret-key enforcement and environment detection.
- `routes/` — auth, categories, equipment, borrowings, users and dashboard stats.
- `services/` — password hashing, atomic JSON storage and catalog helpers.
- `utils/` — validation, response helpers and auth decorators.
- `data/seed.py` — initial sample data; the four JSON files are the live store locally.
- `app.py` — Flask WSGI app exporting `app` (Vercel entrypoint `backend.app:app`).

Install with `python -m pip install -r requirements.txt` from the repository root and run locally with `python backend/app.py`.

On Vercel, JSON files are copied from `backend/data/` into `/tmp/campusequip-data` on cold start and are **not durable**. `CAMPUSEQUIP_SECRET_KEY` is required; `CAMPUSEQUIP_ADMIN_PASSWORD` replaces the seeded admin hash. See the root README for the full deployment and verification instructions.
