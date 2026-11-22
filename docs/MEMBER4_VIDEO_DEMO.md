# Member 4 - 18-minute project video plan

**Deadline from team guide:** 22 November 2026. **Owner:** Member 4 leads the recording and testing section; all members introduce themselves. **Deliverable:** Record a real screen-share video, 15-20 minutes long. This document is a plan; it is **not** a recorded video.

## Before recording (Windows)

1. In `OOP-Project-main`, run `python -m pip install -r backend/requirements.txt`.
2. If you want to show **real Discord delivery**, create a private Discord channel webhook and run `set DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/your-id/your-token` in the same Command Prompt. Do **not** paste the actual URL in your recording, source files, logs, slides, report, or GitHub. Otherwise, Discord delivery remains disabled; the rest of the website works.
3. Start `python run_website.py`, then open `http://localhost:8000/` and `http://localhost:8000/docs`.
4. Open a **second** Command Prompt, change into the `backend` folder, and run `python -m pytest -q`. The expected suite is **157 passed** in the included version.
5. In that second terminal run `python member4_demo.py` for reproducible TF-IDF, root-cause, SLA, and escalation results. It uses `FakeClock` and in-memory data: **does not modify** `data/itsm.db`.
6. If using Discord, open the channel in a browser for the notification segment. Run a real P1 report from the website **after the server starts**; seeded historical alerts do not resend on startup. Protect the webhook URL.
7. Rehearse each workflow and confirm both the site and API are responding before recording.

## Shot-by-shot storyboard (18 minutes)

| Time | Presenter | Live demonstration and what to say |
|---|---|---|
| 0:00-1:30 | All | Introduce each member and their responsibility. One sentence: I-ITSM manages incidents end-to-end while prioritizing, assigning, monitoring, and learning from them. |
| 1:30-3:30 | Member 2 | Display domain UML/architecture; point out ServiceDesk facade, State transitions, Strategy assignment, Observer notifications. |
| 3:30-7:00 | Member 1 | Workflow 1: employee logs in; reports payment outage with ORGANIZATION impact, CRITICAL urgency and 500 users; show P1/priority explanation, auto-assigned technician and notification. |
| 7:00-10:30 | Members 1 and 3 | Workflow 2: technician logs in, acknowledges, starts work, requests reporter information (SLA pauses); reporter provides it; technician resolves; employee verifies, rates and closes. |
| 10:30-14:00 | Member 4 | Workflow 3: run `python member4_demo.py`. Show two payment incidents linked, printer NOT linked, correlation via SSO/dependency graph, SLA breach/escalation after fake clock advance. Show the Discord channel receiving a *new* P1 alert if configured. |
| 14:00-16:00 | Member 3 | Show Swagger `/docs`: missing token 401, wrong role dashboard 403, illegal close 409, bad title 400. Restart the server and show that SQLite preserves a newly created incident. |
| 16:00-18:00 | Members 4 and 2 | Show `python -m pytest -q` and TC62-TC84 in `docs/TEST_CASES.md`. Explain TF-IDF = inverse document frequency weighting + cosine similarity; real Discord HTTP is asynchronous and opt-in. Brief wrap-up. |

## Member 4 speaking notes (2-3 minutes)

> The original duplicate detector used keyword overlap. We added `TfIdfDuplicateDetector`, which normalizes synonyms and weights rare terms more strongly using IDF = log((N+1)/(document-frequency+1))+1. Cosine similarity determines likely duplicates above 0.25, and only open incidents can match. We call the existing `ServiceDesk.set_duplicate_detector` method, without changing its business logic.
>
> We also built `DiscordChannel`, an Observer-compatible notification channel. By setting `DISCORD_WEBHOOK_URL`, urgent events such as P1 assignments, SLA breaches and escalations are posted in a background thread with a five-second timeout, so a network problem does not delay incident processing. Normal events remain in the in-app and email channels. The webhook URL is never committed.
>
> We added automated TF-IDF tests, mocked Discord delivery tests and API tests for login, P1 reporting, permissions, invalid input and illegal state transitions. The backend now collects 157 passing checks on our test run. For the video, we demonstrate the linked payments, a separate printer issue, shared root-cause correlation, alerts and escalation.

## Recording checklist

- [ ] Every member appears/intros themselves at least once.
- [ ] 3 complete workflows demonstrated (employee, technician, smart-feature flow).
- [ ] P1 priority explanation, auto assignment, SLA behavior and root-cause shown.
- [ ] Discord **real message** shown only if a webhook was configured and verified (otherwise explain simulated test).
- [ ] 401/403/409/400 behavior and persistence restart shown.
- [ ] All tests pass, and TC62-TC84 are visible in the documentation.
- [ ] File is 15-20 minutes, with group number in filename as specified in guide: `<group>_OOP_S1_2025-2026_Project`.
- [ ] Keep passwords, JWT secret, webhook URL and tokens off-screen.
- [ ] Upload before 22 November 2026 and share final recording with the group.

## Manual API test record template

Fill this table during the Postman/Swagger walkthrough; automated tests do not prove a live recording or a real Discord delivery.

| Request | Expected result | Actual result | Pass/fail |
|---|---|---|---|
| `POST /api/auth/login` valid credentials | 200 + token | | |
| `POST /api/auth/login` invalid credentials | 401 | | |
| `GET /api/incidents/mine` no token | 401 | | |
| `GET /api/reports/overview` employee token | 403 | | |
| `POST /api/incidents/{id}/close` in ASSIGNED | 409 | | |
| `POST /api/incidents` invalid title | 400 | | |
| `POST /api/incidents` critical payment | 201, P1 | | |
| Stop and restart server, reload reported incident | Incident still present | | |
| New P1 with configured Discord webhook | Message appears in Discord | | |
