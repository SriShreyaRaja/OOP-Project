"""Member 4: optional Discord webhook delivery for urgent notifications.

No webhook URL is stored in the repository. Set DISCORD_WEBHOOK_URL in the shell
before launching. Delivery runs on a daemon thread so an outage cannot delay an
incident workflow; failures are logged without exposing the webhook secret.
"""

from __future__ import annotations

import logging
import threading

import requests

from itsm.domain.notifications import Notification, NotificationChannel

_log = logging.getLogger(__name__)


class DiscordChannel(NotificationChannel):
    name = "discord"

    def __init__(self, webhook_url: str):
        if not webhook_url or not webhook_url.startswith((
            "https://discord.com/api/webhooks/",
            "https://discordapp.com/api/webhooks/",
        )):
            raise ValueError("A valid Discord HTTPS webhook URL is required")
        self._url = webhook_url

    def send(self, notification: Notification) -> None:
        """Queue a webhook request immediately; never block the caller on HTTP."""
        content = (f"[I-ITSM] {notification.subject}\n{notification.body}")[:2000]
        payload = {
            "content": content,
            # Suppress accidental @everyone/@here and role pings in incident text.
            "allowed_mentions": {"parse": []},
        }
        thread = threading.Thread(target=self._deliver, args=(payload,), daemon=True,
                                  name="itsm-discord-notification")
        thread.start()

    def _deliver(self, payload: dict) -> None:
        try:
            response = requests.post(self._url, json=payload, timeout=5)
            response.raise_for_status()
        except requests.RequestException as exc:
            # Never log str(exc): some HTTP clients include the secret URL.
            _log.warning("Discord notification failed (%s); incident was not affected",
                         type(exc).__name__)
