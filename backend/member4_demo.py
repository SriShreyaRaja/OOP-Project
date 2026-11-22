"""Member 4's quick, reproducible demo of the smart features (no SQLite changes).

From the backend folder on Windows: python member4_demo.py
If DISCORD_WEBHOOK_URL is set, P1/urgent events also reach that Discord channel.
"""
from __future__ import annotations

import os

from itsm.domain import IncidentRequest, sample_data
from itsm.domain.common import FakeClock
from itsm.integrations import configure_member4


def main() -> None:
    clock = FakeClock()
    org = sample_data.build(clock)
    desk = org.desk
    configure_member4(desk)
    print("=== Member 4: Smart Features Demo ===")
    print("Discord alerts:", "enabled" if os.getenv("DISCORD_WEBHOOK_URL") else "disabled (optional)")

    first = desk.report_incident(org.get("emp1"), IncidentRequest.builder(
        "Payment application unavailable", "Users cannot complete transactions on the payment app"
    ).service("SVC-PAY").impact("ORGANIZATION").urgency("CRITICAL").affected_users(500).build())
    printer = desk.report_incident(org.get("emp3"), IncidentRequest.builder(
        "Printer jam on floor three", "Paper jam makes the office printer unable to print"
    ).service("SVC-PRINT").build())
    another = desk.report_incident(org.get("emp2"), IncidentRequest.builder(
        "Payment transaction failing", "Payment transactions failing at checkout for our customers"
    ).service("SVC-PAY").build())
    print("\n1. Duplicate detection (TF-IDF)")
    print("   First payment:", first.incident_id, "| Printer:", printer.incident_id)
    print("   New payment:", another.incident_id, "| Linked to:", sorted(another.related_incidents))
    assert first.incident_id in another.related_incidents
    assert printer.incident_id not in another.related_incidents

    sso = desk.report_incident(org.get("emp3"), IncidentRequest.builder(
        "SSO login unavailable", "Users cannot login through the corporate SSO service"
    ).service("SVC-AUTH").impact("ORGANIZATION").urgency("CRITICAL").build())
    print("\n2. Correlation / shared root cause")
    for c in desk.correlations(org.get("manager"))[:2]:
        print("  ", c.service_name, "covers", len(c.incident_ids), "incidents:", c.explanation)
    print("   SSO incident:", sso.incident_id)

    clock.advance(minutes=6)
    monitored = desk.run_monitor()
    print("\n3. Automated SLA / escalation (fake clock +6 minutes)")
    print("   SLA breaches:", monitored.breaches)
    print("   Escalations:", [(iid, role.name) for iid, role in monitored.escalations])
    print("\n4. Other already-built features")
    print("   SLA risk entries:", len(desk.sla_risks(org.get("manager"))))
    print("   What-if DB blast radius:", desk.simulate_failure(org.get("manager"), "SVC-DB").impacted_count)
    print("   Category auto-classification:", first.category)
    print("   Smart assignment:", first.assignment_reason)
    print("\nDone. No files or sample database were changed.")


if __name__ == "__main__":
    main()
