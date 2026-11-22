"""Optional Member 4 integrations. The domain layer remains unchanged."""

from __future__ import annotations

import os

from itsm.domain.service_desk import ServiceDesk
from .tfidf import TfIdfDuplicateDetector


def configure_member4(desk: ServiceDesk, *, webhook_url: str | None = None) -> None:
    """Enable TF-IDF; optionally enable Discord when a webhook is configured.

    Pass ``webhook_url=''`` to force disabled (useful for tests), or omit it to
    read DISCORD_WEBHOOK_URL from the process environment at startup.
    """
    desk.set_duplicate_detector(TfIdfDuplicateDetector(0.25))
    url = os.environ.get("DISCORD_WEBHOOK_URL", "") if webhook_url is None else webhook_url
    if url and url.strip():
        from .discord import DiscordChannel

        desk.add_notification_channel(DiscordChannel(url.strip()))
