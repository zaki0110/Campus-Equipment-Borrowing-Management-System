# CampusEquip — Increment 1 (layout + authentication)

Campus Equipment Borrowing Management System. This increment delivers the project
folder layout, a Flask REST API for authentication, and the existing login and
register pages connected to that API through `fetch()`. The dashboard page is kept
as the original prototype for now; its API integration is planned for a later increment.

## Requirements

- Python 3.10+
- Flask 3.x (Werkzeug, used for password hashing, ships with Flask)

## Install

```bash
cd campusequip
python -m pip install -r backend/requirements.txt
```

## Run

From the `campusequip` directory:

```bash
python backend/app.py
```

Then open <http://127.0.0.1:5000/>. Flask serves both the HTML pages and the API,
so requests use same-origin relative URLs (`/api/...`) and a signed session cookie.

You can also run it as a module: `python -m backend.app`.

## Development accounts

Seeded on first run into `backend/data/users.json` with hashed passwords:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@university.ac.id` | `password123` |
| Student | `john@university.ac.id` | `password123` |

These are development-only credentials. Change them before deploying, and set a
real `CAMPUSEQUIP_SECRET_KEY`.

## Current API endpoints

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register a student (role is always `student`) |
| POST | `/api/auth/login` | Public | Verify credentials, start a session |
| POST | `/api/auth/logout` | Authenticated | Clear the session |
| GET | `/api/auth/me` | Authenticated | Get the current user |

JSON is used for requests and responses. Errors return `{"error": "..."}` with
status codes 400 (validation), 401 (unauthenticated), 409 (duplicate email),
404 and 405.

## Data storage

No database is used. Users live in `backend/data/users.json`. Passwords are stored
only as Werkzeug PBKDF2 hashes; the API never returns the hash. Override the data
location with `CAMPUSEQUIP_DATA_DIR` (used by the tests).

## Tests

```bash
cd campusequip
python -m unittest discover -s tests -v
```

Covers registration (success, duplicate email, invalid input, forced student role),
login (success, wrong password, missing fields), `me`, logout, and static page serving.

## Structure

```
campusequip/
├── frontend/
│   ├── campus-equipment-frontend.html   (unchanged prototype dashboard)
│   ├── login.html  register.html
│   └── assets/css/styles.css
│       assets/js/api.js auth.js login.js register.js
├── backend/
│   ├── app.py  config.py  requirements.txt
│   ├── routes/auth.py
│   ├── services/store.py  auth_service.py
│   ├── utils/responses.py  validation.py  decorators.py
│   └── data/users.json   (generated on first run)
└── tests/test_auth.py
```

## Not implemented yet

The following are planned for later increments and are not claimed as working:

- Dashboard statistics and equipment catalog loaded from the API (the current
  dashboard still uses its original in-browser sample data).
- Equipment, category, user, and borrowing CRUD endpoints.
- Borrowing workflow (request, approve, reject, handover, return) and stock rules.
- Equipment detail and borrowing history pages.
- Full API documentation, LICENSE, and the `campusequip.zip` delivery archive.
