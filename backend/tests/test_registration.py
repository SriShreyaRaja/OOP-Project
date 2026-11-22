"""Employee self-registration: real endpoint, authorization and SQLite persistence."""
import importlib
import uuid

import pytest
from fastapi.testclient import TestClient

from itsm.api.init_db import open_desk
from itsm.domain.common import Role
from itsm.domain.exceptions import UnauthorizedOperationError, ValidationError
from itsm.domain.factory import UserFactory


@pytest.fixture
def client(tmp_path, monkeypatch):
    api = importlib.import_module("api.main")
    desk, storage, _ = open_desk(str(tmp_path / "api-registration.db"))
    monkeypatch.setattr(api, "desk", desk)
    monkeypatch.setattr(api, "storage", storage)
    with TestClient(api.app) as test_client:
        yield test_client


def test_employee_registration_and_login_api(client):
    email = f"signup-{uuid.uuid4().hex[:12]}@example.org"
    if True:
        created = client.post("/api/auth/register", json={
            "name": "New Teammate", "email": email.upper(), "password": "NewPassw0rd!"
        })
        assert created.status_code == 201, created.text
        payload = created.json()
        assert payload["user"]["role"] == "EMPLOYEE"
        assert payload["user"]["email"] == email
        assert payload["token"]
        token = {"Authorization": "Bearer " + payload["token"]}
        assert client.get("/api/incidents/mine", headers=token).status_code == 200
        assert client.get("/api/reports/overview", headers=token).status_code == 403
        logged = client.post("/api/auth/login", json={"email": email, "password": "NewPassw0rd!"})
        assert logged.status_code == 200
        assert logged.json()["user"]["userId"] == payload["user"]["userId"]
        duplicate = client.post("/api/auth/register", json={
            "name": "Second Attempt", "email": email, "password": "NewPassw0rd!"
        })
        assert duplicate.status_code == 400
        assert duplicate.json()["error"] == "INVALID_INPUT"


def test_registration_rejects_weak_password_and_invalid_email(client):
    if True:
        for body in (
            {"name": "Tester", "email": "test@example.org", "password": "abcdefgh"},
            {"name": "Tester", "email": "not-an-email", "password": "Passw0rd!"},
            {"name": "X", "email": "test@example.org", "password": "Passw0rd!"},
        ):
            response = client.post("/api/auth/register", json=body)
            assert response.status_code == 400, response.text
        # Extra role fields cannot change the new account's role.
        e = f"role-{uuid.uuid4().hex[:12]}@example.org"
        r = client.post("/api/auth/register", json={
            "name": "User Role Test", "email": e, "password": "Passw0rd!", "role": "SYSTEM_ADMIN"
        })
        assert r.status_code == 201
        assert r.json()["user"]["role"] == "EMPLOYEE"


def test_public_registration_is_employee_only_and_persists(tmp_path):
    db = str(tmp_path / "accounts.db")
    desk, storage, _ = open_desk(db, seed_if_empty=False)
    try:
        employee = UserFactory.create("EMPLOYEE", "E-UNIQUE", "A New Employee", "me@example.org", "Passw0rd!")
        saved = desk.self_register_employee(employee)
        assert saved.role == Role.EMPLOYEE
        assert desk.login("me@example.org", "Passw0rd!").user_id == saved.user_id
        with pytest.raises(ValidationError):
            desk.self_register_employee(UserFactory.create("EMPLOYEE", "E-OTHER", "Test User", "me@example.org", "Passw0rd!"))
        with pytest.raises(UnauthorizedOperationError):
            desk.self_register_employee(UserFactory.create("SYSTEM_ADMIN", "A-FAKE", "An Admin", "admin@example.org", "Passw0rd!"))
    finally:
        storage.close()
    desk2, storage2, _ = open_desk(db, seed_if_empty=False)
    try:
        assert desk2.login("me@example.org", "Passw0rd!").user_id == "E-UNIQUE"
        assert desk2.user("E-UNIQUE").encoded_password_hash() != "Passw0rd!"
    finally:
        storage2.close()
