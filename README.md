# CampusEquip — Campus Equipment Borrowing Management System

CampusEquip lets students borrow campus equipment and gives administrators one place to manage inventory, approve requests and record returns. The frontend is plain HTML/CSS/vanilla JavaScript, the backend is a Flask REST API, and both communicate over HTTP with JSON. Data is stored in JSON files — no database is used.

## Technology stack

- Frontend: HTML5, CSS3, vanilla JavaScript, Fetch API
- Backend: Python 3.13, Flask 3.x, Werkzeug password hashing
- Storage: JSON files (committed seed data; ephemeral `/tmp` on Vercel)
- Hosting: Vercel Services (frontend and backend services in one project)
- Source control: GitHub

## Project structure

```text
campusequip/
├── backend/app.py               Flask WSGI app (entrypoint backend.app:app)
├── vercel.json                  Vercel Services config and public rewrites
├── requirements.txt             Root dependency manifest for Vercel
├── .env.example                 Template for local environment variables
├── .python-version              3.13
├── frontend/
│   ├── login.html  register.html
│   ├── campus-equipment-frontend.html
│   ├── equipment-detail.html  borrowing-history.html
│   ├── assets/css/styles.css
│   └── assets/js/config.js      Central API base URL
│       assets/js/api.js         Fetch wrapper (GET/POST/PUT/DELETE)
│       assets/js/auth.js  login.js  register.js  dashboard.js
│       assets/js/equipment-detail.js  borrowing-history.js
├── backend/
│   ├── app.py  config.py  requirements.txt
│   ├── data/seed.py and the four seed JSON files
│   ├── routes/  services/  utils/
│   └── README.md
├── tests/                       34 unittest cases
├── frontend/README.md
├── LICENSE
└── README.md
```

## Local installation and development

Python 3.10+ is required (3.13 recommended).

```bash
cd campusequip
python -m pip install -r requirements.txt
cp .env.example .env
```

`requirements.txt` and `backend/requirements.txt` are identical and pin Flask 3.1.3, python-dotenv 1.2.2 and Werkzeug 3.1.8. Either manifest installs the full backend in one command.

Fill in `.env` before running the app:

| Variable | Local default | Purpose |
|---|---|---|
| `CAMPUSEQUIP_SECRET_KEY` | generated at startup | Signs session cookies. The generated key is random per process, so every session is invalidated when the app is restarted; set a stable value to keep sessions. **Required on Vercel.** |
| `CAMPUSEQUIP_ADMIN_PASSWORD` | unset | Replaces the seeded admin hash when seed data is copied on cold start. |
| `CAMPUSEQUIP_DATA_DIR` | `backend/data/` | Writable JSON directory; override to isolate development data. |
| `CAMPUSEQUIP_SEED_PASSWORD` | generated at startup | Password used by `seed_users()` when a JSON store must be created from scratch. It does not change passwords of accounts already stored in `backend/data/users.json`. |
| `HOST` | `127.0.0.1` | Bind address for `python backend/app.py`. |
| `PORT` | `5000` | Port for `python backend/app.py`. |
| `FLASK_DEBUG` | `false` | Set to `true`/`1` to enable Flask debug mode; keep the safe default otherwise. |

`VERCEL` and `VERCEL_ENV` are set by Vercel automatically and should not be set locally.

Run the backend with:

```bash
python backend/app.py
```

Open <http://127.0.0.1:5000/>. Flask serves both the frontend files and the API; the frontend is plain HTML/CSS/vanilla JavaScript and needs no build step or separate server. When the page is served from `localhost` or `127.0.0.1` on a port other than 3000, `frontend/assets/js/config.js` points requests at `http://127.0.0.1:5000/api`. When served from a Vercel domain (or `vercel dev` on port 3000), it uses the same-origin `/api` path. No deployed page ever calls localhost.

The committed seed accounts are `admin@university.ac.id`, `john@university.ac.id` and `sarah@university.ac.id`. Their stored hashes correspond to the legacy public demo password; change these passwords through the authenticated admin API before using real data. `CAMPUSEQUIP_SEED_PASSWORD` applies only to stores created from scratch, for example when `CAMPUSEQUIP_DATA_DIR` points to a new directory. Public registration always creates a student; administrator accounts come from seed data or the authenticated admin API.

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

### Development versus production

| Aspect | Development | Production (Vercel) |
|---|---|---|
| Secret key | random per process if unset; sessions reset on restart | `CAMPUSEQUIP_SECRET_KEY` required; the app refuses to start without it |
| Cookies | HTTPOnly, SameSite=Lax, `Secure` off | same plus `Secure` on |
| Storage | writable `backend/data/` JSON files | ephemeral `/tmp/campusequip-data`, per function instance |
| Admin password | seeded hash or changed via the admin API | `CAMPUSEQUIP_ADMIN_PASSWORD` overrides the seeded hash on cold start |
| Entry point | `python backend/app.py` with `HOST`, `PORT`, `FLASK_DEBUG` | `backend.app:app` from `vercel.json` |

`HOST`, `PORT`, `FLASK_DEBUG` and `CAMPUSEQUIP_SEED_PASSWORD` are development-only; Vercel imports the WSGI app directly and sets `VERCEL`/`VERCEL_ENV` itself.

## Deploy to Vercel

1. Push the repository to GitHub. The repository is already connected at `https://github.com/zaki0110/Campus-Equipment-Borrowing-Management-System.git`.
2. In Vercel, choose **Add New → Project** and import that repository. Leave the root directory as the repository root. Vercel Services is a Beta feature; enable it for the project if prompted.
3. `vercel.json` defines two services in this single project: `frontend` with root `frontend/`, and `backend` with root `.`, framework `flask` and entrypoint `backend.app:app` (the `app` exported by `backend/app.py`). Top-level rewrites send `/api` and `/api/*` to the backend first, then send every other path to the frontend. The frontend service rewrites `/` to `/login.html`, so the login page is shown without duplicating its markup. The backend service bundles the four seed JSON files. Flask routes keep their `/api/` prefixes because Vercel passes the original path to the service. Leave Build Command and Output Directory at their defaults.
4. Add Environment Variables in the Vercel project settings:

| Variable | Value | Purpose |
|---|---|---|
| `CAMPUSEQUIP_SECRET_KEY` | a long random string | Signs session cookies. **Required on Vercel**; the app refuses to start without it |
| `CAMPUSEQUIP_ADMIN_PASSWORD` | a strong password | Replaces the seeded admin password hash on cold start |
| `CAMPUSEQUIP_DATA_DIR` | `/tmp/campusequip-data` | Writable temporary JSON location (also the default on Vercel) |

`VERCEL` and `VERCEL_ENV` are set by Vercel automatically. Do not set them yourself. `HOST`, `PORT`, `FLASK_DEBUG` and `CAMPUSEQUIP_SEED_PASSWORD` apply only to `python backend/app.py` and are not used by the Vercel WSGI entrypoint. The Python version comes from `.python-version` (3.13).

5. Click **Deploy**. The first deployment may take a few minutes while the Python runtime is prepared.
6. Production URL placeholder: `https://<your-project>.vercel.app`. Replace this in any report with the real URL after deployment.

For a local preview that matches production, install the CLI with `npm i -g vercel`, run `vercel link`, then `vercel env pull` and `vercel dev`. On port 3000 the frontend uses same-origin `/api` requests.

## API endpoints

All responses are JSON. Errors use `{"error": "..."}` with 400, 401, 403, 404, 405 and 409.

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/api/health` | Public | Status and persistence mode |
| POST | `/api/auth/register` | Public | Register a student |
| POST | `/api/auth/login` | Public | Start a session |
| POST | `/api/auth/logout` | Authenticated | Clear the session |
| GET | `/api/auth/me` | Authenticated | Current user |
| GET | `/api/users` | Admin | List users (`?search=`) |
| GET | `/api/users/{id}` | Admin or self | Get a user |
| POST | `/api/users` | Admin | Create a user |
| PUT | `/api/users/{id}` | Admin | Update a user |
| DELETE | `/api/users/{id}` | Admin | Delete a user (blocked when borrowings exist or it is the last admin) |
| GET | `/api/categories` | Authenticated | List categories |
| GET | `/api/categories/{id}` | Authenticated | Get a category |
| POST | `/api/categories` | Admin | Create a category |
| PUT | `/api/categories/{id}` | Admin | Update a category |
| DELETE | `/api/categories/{id}` | Admin | Delete a category (blocked while equipment uses it) |
| GET | `/api/equipment` | Authenticated | List equipment (`?search=&category_id=&status=`) |
| GET | `/api/equipment/{id}` | Authenticated | Get equipment |
| POST | `/api/equipment` | Admin | Create equipment |
| PUT | `/api/equipment/{id}` | Admin | Update equipment |
| DELETE | `/api/equipment/{id}` | Admin | Delete equipment (blocked while a request is active) |
| GET | `/api/borrowings` | Authenticated | Own records; admins see all (`?status=`) |
| GET | `/api/borrowings/{id}` | Owner or admin | Get a record |
| POST | `/api/borrowings` | Authenticated | Submit a Pending request |
| PUT | `/api/borrowings/{id}/approve` | Admin | Approve a Pending request |
| PUT | `/api/borrowings/{id}/reject` | Admin | Reject a Pending request |
| PUT | `/api/borrowings/{id}/borrow` | Admin | Hand over equipment (decreases stock) |
| PUT | `/api/borrowings/{id}/return` | Admin | Record a return (increases stock) |
| DELETE | `/api/borrowings/{id}` | Owner/admin | Delete a pending or inactive record |
| GET | `/api/dashboard/stats` | Authenticated | Computed statistics, scoped by role |

Passwords are hashed with Werkzeug scrypt and never returned. Role checks are enforced on the backend.

## Storage limitations on Vercel — read this

Vercel Functions have a read-only filesystem except for temporary storage. On Vercel the app therefore:

- the backend service copies the four committed seed JSON files into `/tmp/campusequip-data` on cold start,
- keeps all mutations in that temporary directory, and
- prints a startup warning and reports `"persistence": "ephemeral"` from `/api/health`.

**Changes are not permanently saved on Vercel.** They are per function instance, reset on cold start, and are not shared between users or instances. The deployment is suitable for a demonstration of the workflow, not for real records. No database or external object storage has been introduced. If durable storage is required, an external object store must be approved and designed before it is added — do not assume the current deployment already has it.

Locally, files in `backend/data/` are writable and persist normally.

## Deployment verification checklist

Run these only after a real deployment succeeds. Replace `<url>` with the Vercel domain.

1. [ ] Deployment status is **Ready** in the Vercel Deployments tab; build logs have no errors
2. [ ] `<url>/` loads the login page
3. [ ] `<url>/login.html` and `<url>/register.html` load
4. [ ] `<url>/campus-equipment-frontend.html` loads after login (student and admin)
5. [ ] `<url>/assets/css/styles.css` and `<url>/assets/js/config.js` return 200
6. [ ] `<url>/api/health` returns `{"status":"ok",...}`
7. [ ] `<url>/api/equipment` returns 401 when unauthenticated, 200 after login
8. [ ] Login, registration, dashboard stats, approve/handover/return work end to end
9. [ ] Browser DevTools Network tab shows no request to `127.0.0.1` or `localhost`
10. [ ] Browser console has no critical errors
11. [ ] Vercel runtime logs have no critical errors
12. [ ] `/api/health` reports `ephemeral`, and the limitation above is understood

Verification report template:

```text
Deployment URL:
Deployment ID:
Build status:
Verified by:
Date:
Checks passed:
Checks failed / notes:
Screenshot: Vercel Deployments tab + deployment detail page
```

### How to capture the Vercel Deployment tab screenshot

1. Sign in at <https://vercel.com> and open the CampusEquip project.
2. Open the **Deployments** tab and select the deployment you want to document.
3. Keep the deployment URL, status and timestamp visible. If you need build details, open **Build Logs** and capture them in a second image.
4. Use your OS screenshot tool (Windows: `Win + Shift + S`, Snipping Tool, or a browser screenshot extension) and save the image for the assignment submission.

## Unfinished features and limitations

- No password reset or email notifications.
- No durable shared storage on Vercel, as described above.
- No file/image upload; equipment images are paths or labels in seed data.
- Deployment has not been verified by this repository alone — Vercel account access is required to run the checklist.

## License

MIT. See `LICENSE`.
