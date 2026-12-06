# CampusEquip — Campus Equipment Borrowing Management System

A full-stack web application for managing campus equipment borrowing. Students can
browse equipment, submit requests and track their history; administrators manage
equipment, categories and users, and process the full borrowing lifecycle.

The frontend is plain HTML/CSS/vanilla JavaScript and the backend is a Flask REST
API. They communicate over HTTP with JSON. Data is persisted in JSON files — no
database is used.

## Requirements

- Python 3.10+
- Flask 3.x (Werkzeug ships with Flask and provides password hashing)

No frontend build step and no other dependencies are required.

## Install

```bash
cd campusequip
python -m pip install -r backend/requirements.txt
```

## Run

From the project root:

```bash
python backend/app.py
```

Then open <http://127.0.0.1:5000/>. Flask serves both the HTML pages and the API,
so the frontend uses same-origin relative URLs (`/api/...`) and a signed session
cookie. CORS is therefore not needed.

You can also run the app as a module: `python -m backend.app`.

Set `CAMPUSEQUIP_SECRET_KEY` to a real secret before any non-development use.
`CAMPUSEQUIP_DATA_DIR` overrides where the JSON files are read from and written to.

## Development accounts

Seeded into `backend/data/users.json` on first run with hashed passwords:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@university.ac.id` | `password123` |
| Student | `john@university.ac.id` | `password123` |
| Student | `sarah@university.ac.id` | `password123` |

These are development-only credentials. Change them before deploying. Public
registration always creates a `student` account; administrator accounts can only
be created through the authenticated admin API or the seed data.

## Pages

| Page | Purpose |
|---|---|
| `login.html` | Sign in; redirects to the shared dashboard, which adapts to the signed-in role |
| `register.html` | Public student registration |
| `campus-equipment-frontend.html` | Role-aware dashboard: catalog, filters, borrowing records, and admin management sections |
| `equipment-detail.html` | Equipment image, category, description, availability and request button |
| `borrowing-history.html` | Status-filterable borrowing history with request details |

The dashboard renders student or administrator views from `/api/auth/me`. All
protected pages redirect unauthenticated visitors to `login.html`, and
administrator-only controls are backed by server-side role checks.

## API endpoints

All responses are JSON. Errors use `{"error": "..."}` with status codes 400
(validation), 401 (unauthenticated), 403 (forbidden), 404, 405 and 409 (conflict).

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register a student (role is always `student`) |
| POST | `/api/auth/login` | Public | Verify credentials and start a session |
| POST | `/api/auth/logout` | Authenticated | Clear the session |
| GET | `/api/auth/me` | Authenticated | Get the current user |
| GET | `/api/users` | Admin | List users (`?search=`) |
| GET | `/api/users/{id}` | Admin or self | Get a user |
| POST | `/api/users` | Admin | Create a user (student or admin) |
| PUT | `/api/users/{id}` | Admin | Update a user; password optional |
| DELETE | `/api/users/{id}` | Admin | Delete a user (blocked if borrowings exist or it is the last admin) |
| GET | `/api/categories` | Authenticated | List categories |
| GET | `/api/categories/{id}` | Authenticated | Get a category |
| POST | `/api/categories` | Admin | Create a category |
| PUT | `/api/categories/{id}` | Admin | Update a category |
| DELETE | `/api/categories/{id}` | Admin | Delete a category (blocked while equipment uses it) |
| GET | `/api/equipment` | Authenticated | List equipment (`?search=&category_id=&status=`) |
| GET | `/api/equipment/{id}` | Authenticated | Get equipment |
| POST | `/api/equipment` | Admin | Create equipment |
| PUT | `/api/equipment/{id}` | Admin | Update equipment |
| DELETE | `/api/equipment/{id}` | Admin | Delete equipment (blocked while a request is pending or active) |
| GET | `/api/borrowings` | Authenticated | List own records; admins see all (`?status=`) |
| GET | `/api/borrowings/{id}` | Owner or admin | Get a borrowing record |
| POST | `/api/borrowings` | Authenticated | Submit a Pending request (admins may pass `user_id`) |
| PUT | `/api/borrowings/{id}/approve` | Admin | Approve a Pending request (no stock change) |
| PUT | `/api/borrowings/{id}/reject` | Admin | Reject a Pending request |
| PUT | `/api/borrowings/{id}/borrow` | Admin | Hand over approved equipment (decreases stock) |
| PUT | `/api/borrowings/{id}/return` | Admin | Record a return (increases stock, sets `actual_return_date`) |
| DELETE | `/api/borrowings/{id}` | Owner/admin | Delete a pending request (admin may also delete inactive records) |
| GET | `/api/dashboard/stats` | Authenticated | Computed statistics (own scope for students, all for admins) |

### Borrowing rules

- A request needs an existing equipment item, a positive whole-number quantity,
  valid ISO dates with `return_date >= borrow_date`, and a purpose. It starts as
  `Pending` and cannot exceed available stock.
- Approval and rejection only apply to `Pending` requests. Approval does **not**
  change equipment stock; it checks that stock is still sufficient.
- Handover (`Borrowed`) applies to `Approved` requests and decreases
  `available_quantity`. Rejecting never decreases stock.
- Return applies only to `Borrowed` records, sets `actual_return_date`, raises
  `available_quantity` back up to `quantity`, and cannot be repeated.
- Equipment status is derived from stock: `Available` when stock exists,
  `Borrowed` at zero stock, and `Unavailable` when an admin intentionally marks
  it unavailable.

## Data storage

No database is used. The initial seed files live in `backend/data/`:
`users.json`, `categories.json`, `equipment.json` and `borrowings.json`. Only
these four seed files are version-controlled; other runtime JSON and temporary
files under `backend/data/` are excluded by `.gitignore`. Any missing file is
regenerated from the seed functions in `backend/data/seed.py` on startup.
Passwords are stored only as Werkzeug scrypt hashes and are never returned by
the API. Writes are atomic (a temporary file is written and then renamed).

## Tests

```bash
cd campusequip
python -m unittest discover -s tests -v
```

21 tests cover registration/login/logout, authorization, all CRUD endpoints,
search and filters, role-scoped reads, dashboard statistics, and the borrowing
lifecycle including stock consistency and duplicate-return prevention. Tests use
a temporary data directory so they never modify the sample data.

## Structure

```
campusequip/
├── frontend/
│   ├── login.html (served at /)  register.html
│   ├── campus-equipment-frontend.html
│   ├── equipment-detail.html  borrowing-history.html
│   ├── assets/css/styles.css
│   └── assets/js/{api,auth,login,register,dashboard,equipment-detail,borrowing-history}.js
├── backend/
│   ├── app.py  config.py  requirements.txt
│   ├── data/{seed.py, users.json, categories.json, equipment.json, borrowings.json}
│   ├── routes/{auth,categories,equipment,borrowings,users,dashboard}.py
│   ├── services/{auth_service,store,catalog}.py
│   └── utils/{decorators,responses,validation}.py
├── tests/{test_auth.py, test_api.py}
├── LICENSE
└── README.md
```

## Delivery archive

`campusequip.zip` contains the deployable project. It excludes `.git/`,
`__pycache__/`, `.venv/`, temporary files and the ZIP itself. To recreate it,
copy the project to a staging folder without those paths and compress that
folder as `campusequip.zip`.

## Known limitations

- There is no password reset; the login page links to a message asking users to
  contact the campus administrator.
- Equipment images are emoji strings in the sample data; the detail page also
  renders a real image when the `image` field is a path or URL.
- Admin-created users are assigned a password by the administrator; there is no
  email delivery mechanism.
