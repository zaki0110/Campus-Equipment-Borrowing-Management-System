# CampusEquip backend

Flask REST API with JSON-file persistence (no database).

- `app.py` — app factory, ephemeral data bootstrap on Vercel, health route, static page serving.
- `config.py` — paths, session settings, secret-key enforcement and environment detection.
- `routes/` — auth, categories, equipment, borrowings, users and dashboard stats.
- `services/` — password hashing, atomic JSON storage and catalog helpers.
- `utils/` — validation, response helpers and auth decorators.
- `data/seed.py` — initial sample data; the four JSON files are the live store locally.
- `app.py` — Flask WSGI app exporting `app` (Vercel entrypoint `backend.app:app`).

Install with `python -m pip install -r requirements.txt` from the repository root, copy `.env.example` to `.env` and fill in the values, then run locally with `python backend/app.py`. `HOST` defaults to `127.0.0.1`, `PORT` to `5000` and `FLASK_DEBUG` to `false`. If `CAMPUSEQUIP_SECRET_KEY` is unset locally, a random key is generated at startup and all sessions are invalidated on restart; `CAMPUSEQUIP_SEED_PASSWORD` only affects stores created from scratch and never changes existing account passwords.

On Vercel, JSON files are copied from `backend/data/` into `/tmp/campusequip-data` on cold start and are **not durable**. `CAMPUSEQUIP_SECRET_KEY` is required; `CAMPUSEQUIP_ADMIN_PASSWORD` replaces the seeded admin hash. `backend/data/borrowings.json` is runtime data and is not tracked by Git; on Vercel it is recreated by `seed_borrowings()` when absent. See the root README for the full deployment and verification instructions.
