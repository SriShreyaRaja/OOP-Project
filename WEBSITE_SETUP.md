# Run the connected I-ITSM website

This project serves **the existing frontend and FastAPI backend together**.

## Requirements
- Python 3.10 or newer
- An internet connection for the one-time dependency installation. The admin chart also loads Chart.js from a CDN.

## One-time setup
Open a terminal **in this project root folder** (where `run_website.py` lives):

```bash
python -m pip install -r backend/requirements.txt
```

## Start the website

```bash
python run_website.py
```

Open **http://localhost:8000/** in your browser.

**Sample accounts** (password: `Passw0rd!`):
- Employee: `ravi@corp.in`
- Technician: `tara@corp.in`
- Admin: `asha@corp.in`

Use Ctrl+C in the terminal to stop the website.

## What's connected
- Login: frontend -> `/api/auth/login` -> actual backend authentication.
- Employee pages: list, report, inspect and update incidents.
- Technician pages: workload, queue, incident investigation and actions.
- Admin pages: dashboard, incident search/audit and strategy controls.
- API docs: **http://localhost:8000/docs**.
- Incident records and changes are stored in SQLite at `data/itsm.db`.
- The first run automatically seeds the database with example users/incidents. Later launches reuse the database.

## Files added / adjusted
- **Added `run_website.py`:** single entry point that launches backend API and hosts the existing HTML, CSS and JS. It changes only the `/` health response into a redirect to `/index.html`.
- **Added `WEBSITE_SETUP.md`:** these launch instructions.
- **Adjusted `frontend/js/api.js`:** the API address now follows the website origin rather than always pointing to `localhost:8000`, allowing other hostnames and ports.
- **Adjusted `frontend/admin/search.html`:** audit entries render using the actual backend field names.
- All other original backend and frontend files remain unchanged.

## Hosting on another machine

```bash
python run_website.py --host 0.0.0.0 --port 8000
```

Visit `http://<computer-ip>:8000/` from a device on the same network (if permitted by your firewall). This is a development server, not a hardened public deployment. Change sample passwords and set a strong `JWT_SECRET_KEY` before exposing to external networks.

## Test

```bash
cd backend
python -m pytest -q
```

The existing backend tests pass (134/134 on the integrated project).

## Member 4: Smart features, tests, Discord (optional)

- **TF-IDF duplicate matching is on automatically** when the API starts, using the existing `ServiceDesk.set_duplicate_detector(...)` extension point. Only open incidents qualify.
- **Discord notifications are opt-in.** In Windows Command Prompt, before starting the website, configure your private webhook:

  ```cmd
  set DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR_ID/YOUR_TOKEN
  python run_website.py
  ```

  Do not paste your real webhook into tracked files, screenshots or GitHub. Without this variable, normal in-app and email notifications work as before. When configured, only urgent events use Discord. Webhook requests run in daemon threads with a five-second network timeout. The first-run seed data is historical; report a **new** P1 incident to trigger a message.
- **Run automated checks** from the project folder: `cd backend` and `python -m pytest -q` (160 checks for this updated edition). These mock Discord HTTP requests, so no real messages are sent during the tests.
- **Run a repeatable smart-feature demo** from `backend` with `python member4_demo.py`. It uses an in-memory FakeClock and leaves the real SQLite database alone.
- **Video and test checklist:** `docs/MEMBER4_VIDEO_DEMO.md` and `docs/TEST_CASES.md` (TC62-TC84).

### Member 4 additions and minimal integration change

New: `backend/itsm/integrations/{__init__.py,tfidf.py,discord.py}`, `backend/tests/{test_tfidf.py,test_discord.py,test_api.py}`, `backend/member4_demo.py`, and `docs/MEMBER4_VIDEO_DEMO.md`.

Minimal changes: `backend/api/main.py` loads the integrations after opening the ServiceDesk; `backend/requirements.txt` adds `requests` for Discord; `docs/TEST_CASES.md` lists new cases. The domain code and frontend pages were not changed for Member 4.

## Updated employee UI and new employee accounts

This edition adds separate `/index.html` (sign-in) and `/signup.html` (employee account creation). The login page no longer autofills a sample password. Public sign-up creates employee-only accounts through ServiceDesk and stores password hashes in SQLite; technician/admin accounts continue to be provisioned by admins. The employee incident list now shows status, service, and category instead of always displaying the full priority formula; the formula remains available in the detail view on demand. Search, status filters, step progress, message updates, feedback stars and a clearer reporting form have been added. See `NEW_UI_AND_SIGNUP.md` for the full change log and the safe instructions for moving your previous local SQLite database.
