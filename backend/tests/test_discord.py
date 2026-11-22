"""Member 4 test cases: asynchronous webhook alerts and urgent-event policy.

Requests are mocked: no real Discord messages are sent by automated tests.
"""
from datetime import datetime, timezone
from threading import Event
from types import SimpleNamespace

import pytest
import requests

from itsm.domain.common import EventType
from itsm.domain.events import DomainEvent
from itsm.domain.notifications import Notification, NotificationService
from itsm.integrations import configure_member4
from itsm.integrations.discord import DiscordChannel

WEBHOOK = "https://discord.com/api/webhooks/test-id/test-token"


def notification():
    return Notification("T201", "T201", "discord", "INC1001: SLA breached",
                        "Critical payment outage", datetime.now(timezone.utc), True)


def event(urgent):
    return DomainEvent(EventType.SLA_BREACHED, "INC1001", "SYSTEM",
                       datetime.now(timezone.utc), "SLA exceeded", recipients=("T201",),
                       urgent=urgent)


def test_requires_https_discord_webhook():
    for bad in ("", "http://discord.com/api/webhooks/1/2", "https://example.com/steal"):
        with pytest.raises(ValueError):
            DiscordChannel(bad)


def test_webhook_request_runs_on_daemon_thread(monkeypatch):
    posted = Event()
    requests_seen = []

    def fake_post(url, json, timeout):
        requests_seen.append((url, json, timeout))
        posted.set()
        return SimpleNamespace(raise_for_status=lambda: None)

    monkeypatch.setattr(requests, "post", fake_post)
    DiscordChannel(WEBHOOK).send(notification())
    assert posted.wait(timeout=3), "background webhook POST never happened"
    assert requests_seen[0][0] == WEBHOOK
    assert requests_seen[0][2] == 5
    assert "Critical payment outage" in requests_seen[0][1]["content"]
    assert requests_seen[0][1]["allowed_mentions"] == {"parse": []}


def test_only_urgent_notifications_go_to_discord(monkeypatch):
    posted = Event()

    def fake_post(url, json, timeout):
        posted.set()
        return SimpleNamespace(raise_for_status=lambda: None)

    monkeypatch.setattr(requests, "post", fake_post)
    svc = NotificationService(lambda uid: SimpleNamespace(user_id=uid))
    svc.register_channel(DiscordChannel(WEBHOOK))
    svc.on_event(event(False))
    assert not posted.is_set()
    svc.on_event(event(True))
    assert posted.wait(timeout=3)


def test_network_failure_is_logged_without_leaking_secret(monkeypatch, caplog):
    def fake_post(url, json, timeout):
        raise requests.Timeout("contains-secret-token")

    monkeypatch.setattr(requests, "post", fake_post)
    channel = DiscordChannel(WEBHOOK)
    with caplog.at_level("WARNING"):
        channel._deliver({"content": "Hello"})
    assert "Discord notification failed" in caplog.text
    assert "contains-secret-token" not in caplog.text
    assert "test-token" not in caplog.text


def test_missing_webhook_keeps_in_app_and_email_only(env, monkeypatch):
    monkeypatch.delenv("DISCORD_WEBHOOK_URL", raising=False)
    configure_member4(env.desk)
    assert env.desk.channel("in_app")
    assert env.desk.channel("email")
    with pytest.raises(KeyError):
        env.desk.channel("discord")


def test_webhook_registers_on_service_desk(env):
    configure_member4(env.desk, webhook_url=WEBHOOK)
    assert isinstance(env.desk.channel("discord"), DiscordChannel)


def test_reporting_real_p1_emits_discord_webhook(env, monkeypatch):
    posted = Event()
    seen = []

    def fake_post(url, json, timeout):
        seen.append(json["content"])
        posted.set()
        return SimpleNamespace(raise_for_status=lambda: None)

    monkeypatch.setattr(requests, "post", fake_post)
    configure_member4(env.desk, webhook_url=WEBHOOK)
    report = env.report_payment()
    assert report.priority.name == "P1"
    assert posted.wait(3), "a P1 did not trigger a Discord alert"
    assert any(report.incident_id in content for content in seen)
