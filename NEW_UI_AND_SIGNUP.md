# I-ITSM - Updated employee experience and account creation

This edition keeps the same FastAPI + ServiceDesk + SQLite architecture, all three existing roles, Member 4 integrations, and incident lifecycle. It improves the sign-in, employee dashboard, incident details and report form.

## Run on Windows

Extract the ZIP, open Command Prompt in `OOP-Project-main`, then:

```cmd
python -m pip install -r backend/requirements.txt
python run_website.py
```

Open **http://localhost:8000/**.

- **Sign in:** http://localhost:8000/index.html
- **Create an employee account:** http://localhost:8000/signup.html
- **API documentation:** http://localhost:8000/docs

Existing sample accounts still work (e.g. `ravi@corp.in` / `Passw0rd!`). The login form is intentionally blank, so visitors can enter their own information.

### What sign-up does

1. Accepts a name, email and password, with client-side and backend validation.
2. Calls the new `POST /api/auth/register` endpoint.
3. Creates an **EMPLOYEE** through ServiceDesk, with a salted PBKDF2 password hash and persistence to SQLite.
4. Signs in immediately with the usual JWT and shows that employee's dashboard.
5. Duplicate email addresses and weak passwords are rejected. Admin/technician accounts cannot be self-registered; administrators create them using the existing admin API.

**Important security note:** This is a local/coursework application, not a production-ready public authentication service. Sign-up does not verify email ownership or send password-reset emails. Before public deployment, add email verification, rate limiting, a production JWT secret, HTTPS, restricted CORS and an appropriate account-approval process.

### What changed visually

- Sign-in and sign-up are separate pages with a simple, human tone: **IT issues, handled.**
- Employee dashboard has 3 summary metrics, search, open/resolved filters and compact two-column cards.
- Incident cards show **Status / Service / Category** in place of the priority formula.
- Incident detail page shows a 5-step progress indicator, a contextual next-step description, incident ID copy, messages and a quick-reply button.
- Priority reasoning is available in a collapsed **How was priority decided?** section to preserve the course project's explainability feature.
- Feedback uses clickable stars and is offered only for eligible resolved/closed incidents.
- Note entry is not offered after resolution, matching existing domain restrictions.
- Report form has an easier layout, guidance, character counter and inline validation.
- Technician and admin functionality, backend endpoints, TF-IDF, Discord integration, data models and workflows have not been removed.

### Files changed

**New:**
- `frontend/signup.html`
- `frontend/js/auth.js`
- `frontend/css/modern.css`
- `backend/tests/test_registration.py`
- `NEW_UI_AND_SIGNUP.md`

**Updated for the requested features:**
- `frontend/index.html`
- `frontend/employee/home.html`
- `frontend/employee/details.html`
- `frontend/employee/report.html`
- `frontend/js/api.js` (shared escape/display helpers, JWT clearance on sign-out)
- `backend/api/main.py` (only adds employee registration endpoint)
- `backend/itsm/domain/service_desk.py` (only adds synchronized employee self-registration method)
- `WEBSITE_SETUP.md` and `docs/TEST_CASES.md` (documentation)

All other source files stay intact.

### Keeping incidents from your previous copy

Each project folder uses a local `data/itsm.db`. A newly extracted folder will make its own database on first run. To retain accounts, tickets and notes from the earlier folder, **stop the server** and copy the existing `data/itsm.db` from your previous `OOP-Project-main` into this one. Do not delete your old project until you have checked the copy. Never commit your DB, real passwords or Discord webhook to Git.

### Tests

```cmd
cd backend
python -m pytest
```

Registration tests cover email/password validation, duplicate email, prevention of privileged self-signup, login/authorization, and SQLite survival across restart. The rest of the existing suite is retained.
