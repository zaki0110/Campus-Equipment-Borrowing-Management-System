# CampusEquip frontend

Plain HTML, CSS and vanilla JavaScript. No build step; Flask serves these files directly in development and inside the single Vercel Function in production.

- `login.html` / `register.html` — authentication pages.
- `campus-equipment-frontend.html` — role-aware dashboard with search, filters, modals and admin management sections.
- `equipment-detail.html` / `borrowing-history.html` — small pages using the same `assets/css/styles.css` design tokens.
- `assets/js/config.js` — the only place that decides the API host. Localhost uses `http://127.0.0.1:5000/api`; a Vercel domain (and `vercel dev` on port 3000) uses same-origin `/api`.
- `assets/js/api.js` — fetch wrapper for JSON requests; every caller passes paths beginning with `/api`, and the wrapper applies `API_BASE_URL`.
- `assets/js/auth.js` — session checks, page guards and role-aware navigation.

Every page loads `config.js` before `api.js`. No page hardcodes a localhost URL. Start the backend with `python backend/app.py` (default `HOST=127.0.0.1`, `PORT=5000`), then open <http://127.0.0.1:5000/>. The API host selection in `config.js` is unchanged; no frontend build step or package manager is required.
