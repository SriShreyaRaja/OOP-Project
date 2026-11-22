"""Member 4 API tests against FastAPI + an isolated temporary SQLite DB.

Never uses the normal data/itsm.db. The full suite can run without a server.
"""
import importlib
import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    path = tmp_path_factory.mktemp("member4_api") / "isolated.db"
    old_db = os.environ.get("ITSM_DB")
    old_hook = os.environ.get("DISCORD_WEBHOOK_URL")
    os.environ["ITSM_DB"] = str(path)
    os.environ.pop("DISCORD_WEBHOOK_URL", None)
    try:
        api = importlib.import_module("api.main")
        with TestClient(api.app) as test_client:
            yield test_client
    finally:
        if old_db is None:
            os.environ.pop("ITSM_DB", None)
        else:
            os.environ["ITSM_DB"] = old_db
        if old_hook is not None:
            os.environ["DISCORD_WEBHOOK_URL"] = old_hook


def auth(client, email="ravi@corp.in"):
    r = client.post("/api/auth/login", json={"email": email, "password": "Passw0rd!"})
    assert r.status_code == 200, r.text
    assert r.json()["user"]["email"] == email
    return {"Authorization": "Bearer " + r.json()["token"]}


def test_login_returns_bearer_token_and_user(client):
    h = auth(client)
    assert h["Authorization"].startswith("Bearer ")


def test_login_wrong_password_is_401(client):
    r = client.post("/api/auth/login", json={"email": "ravi@corp.in", "password": "wrong"})
    assert r.status_code == 401
    assert r.json()["error"] == "INVALID_LOGIN"


def test_no_token_and_invalid_token_are_401(client):
    for headers in ({}, {"Authorization": "Bearer not-a-token"}):
        r = client.get("/api/incidents/mine", headers=headers)
        assert r.status_code == 401
        assert r.json()["error"] == "INVALID_LOGIN"


def test_employee_dashboard_is_forbidden_403(client):
    r = client.get("/api/reports/overview", headers=auth(client, "kiran@corp.in"))
    assert r.status_code == 403
    assert r.json()["error"] == "UNAUTHORIZED_OPERATION"


def test_employee_can_report_critical_p1_and_see_it(client):
    r = client.post("/api/incidents", headers=auth(client), json={
        "title": "Production checkout completely unavailable",
        "description": "The live checkout gateway is unavailable to the entire organization.",
        "serviceId": "SVC-PAY", "impact": "ORGANIZATION", "urgency": "CRITICAL",
        "affectedUsers": 500,
    })
    assert r.status_code == 201, r.text
    created = r.json()
    assert created["priority"] == "P1"
    assert created["incidentId"].startswith("INC")
    mine = client.get("/api/incidents/mine", headers=auth(client)).json()
    assert created["incidentId"] in [i["incidentId"] for i in mine]


def test_illegal_close_returns_409(client):
    # The existing seeded payment incident is still ASSIGNED (not RESOLVED).
    mine = client.get("/api/incidents/mine", headers=auth(client)).json()
    open_incident = next(i for i in mine if i["status"] == "ASSIGNED")
    r = client.post(f"/api/incidents/{open_incident['incidentId']}/close", headers=auth(client))
    assert r.status_code == 409
    assert r.json()["error"] == "INVALID_STATE_TRANSITION"


def test_admin_can_open_overview(client):
    r = client.get("/api/reports/overview", headers=auth(client, "asha@corp.in"))
    assert r.status_code == 200
    assert "totalIncidents" in r.json()


def test_invalid_incident_input_is_400(client):
    r = client.post("/api/incidents", headers=auth(client), json={
        "title": "Hi", "description": "This is too short", "impact": "LOW",
    })
    assert r.status_code == 400
    assert r.json()["error"] == "INVALID_INPUT"


def test_api_uses_member4_tfidf_detector(client):
    from api.main import desk
    from itsm.integrations.tfidf import TfIdfDuplicateDetector

    assert isinstance(desk._duplicates, TfIdfDuplicateDetector)
