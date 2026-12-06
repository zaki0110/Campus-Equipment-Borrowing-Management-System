# CampusEquip frontend

Plain HTML, CSS and vanilla JavaScript. No build step; the Flask app serves these
files directly.

- `login.html` / `register.html` — authentication pages.
- `campus-equipment-frontend.html` — role-aware dashboard. The page shell and CSS
  are unchanged from the original prototype; only the data layer was replaced by
  `assets/js/dashboard.js`, which calls the REST API.
- `equipment-detail.html` / `borrowing-history.html` — small pages using the same
  design tokens from `assets/css/styles.css`.
- `assets/js/api.js` — fetch wrapper for JSON requests (GET/POST/PUT/DELETE).
- `assets/js/auth.js` — session checks, page guards and role-aware navigation.

Start the backend first (`python backend/app.py`), then open
<http://127.0.0.1:5000/>. All API calls use same-origin relative URLs.
