# Member 4 implementation handoff

This edition implements Member 4's technical tasks from the I-ITSM Team Guide (pages 11-13) while keeping the existing UI and domain layer unchanged.

## Done

- **TF-IDF duplicates:** `backend/itsm/integrations/tfidf.py` implements `TfIdfDuplicateDetector(DuplicateDetector)` using normalized domain tokens, smoothed IDF, cosine similarity, threshold 0.25 and only open incidents. Registered through `desk.set_duplicate_detector(...)` on API startup.
- **Discord alerts:** `backend/itsm/integrations/discord.py` implements `DiscordChannel(NotificationChannel)`; optional `DISCORD_WEBHOOK_URL` environment variable. Urgent event delivery is asynchronous, has a 5-second timeout, and logs HTTP failures without exposing secrets.
- **Testing:** `backend/tests/test_tfidf.py`, `test_discord.py`, `test_api.py`. Existing tests remain unchanged. **157 automated checks passed** and the separate `test_api_sqlite_restart.py` integration check passed in this environment.
- **Test documentation:** `docs/TEST_CASES.md` now lists TC62-TC84, in addition to the original 61 documented scenarios.
- **Video support:** `docs/MEMBER4_VIDEO_DEMO.md` is an 18-minute run-of-show, speaking notes, record checklist and manual Postman test template.
- **Repeatable demonstration:** `backend/member4_demo.py` prints TF-IDF links, SSO root correlation, fake-clock escalation, and other smart features without changing SQLite.

## Required manual actions

1. Create your own Discord webhook, set `DISCORD_WEBHOOK_URL` in the **same Windows Command Prompt** before running the site, and submit a **new** P1 incident. Verify an alert appears in Discord. This cannot be validated without the team's webhook, and automatic tests never call Discord.
2. Record and submit the real 15-20 minute team video. This package contains a script/plan, **not** the video recording.
3. Complete the manual API test results in `docs/MEMBER4_VIDEO_DEMO.md` and merge this work through the team's feature branch/pull-request flow.

## Minimal impact on existing files

**Changed** `backend/api/main.py` (3 startup lines), `backend/requirements.txt` (Discord dependency), `docs/TEST_CASES.md` (test documentation), and `WEBSITE_SETUP.md` (user instructions). The frontend and all `backend/itsm/domain/` files are unchanged.

**Added** the `backend/itsm/integrations/` package, the three Member 4 test modules, `backend/member4_demo.py`, `docs/MEMBER4_VIDEO_DEMO.md`, and this handoff file.

## Windows run commands

Open Command Prompt inside the unzipped `OOP-Project-main` directory:

```cmd
python -m pip install -r backend/requirements.txt
python run_website.py
```

Then browse `http://localhost:8000/`.

For the tests and demo, in a second terminal:

```cmd
cd backend
python -m pytest -q
python member4_demo.py
python test_api_sqlite_restart.py
```

To enable real Discord alerts (optional), stop the webserver, then in its original terminal:

```cmd
set DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR_ID/YOUR_TOKEN
python run_website.py
```

Never share the actual webhook URL or commit it to GitHub. To disable it again, use `set DISCORD_WEBHOOK_URL=` before restarting the server.
