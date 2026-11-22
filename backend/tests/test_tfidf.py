"""Member 4 test cases: TF-IDF duplicate detection and ServiceDesk wiring."""
from types import SimpleNamespace

import pytest

from itsm.domain.exceptions import DuplicateIncidentError
from itsm.domain.service_desk import IncidentRequest
from itsm.integrations import configure_member4
from itsm.integrations.tfidf import TfIdfDuplicateDetector


def incident(incident_id, title, description, *, open=True):
    return SimpleNamespace(incident_id=incident_id, title=title,
                           description=description, is_open=open)


def test_payment_report_matches_payment_not_printer():
    detector = TfIdfDuplicateDetector(0.25)
    new = incident("NEW", "Payment transaction failing",
                   "Customers unable to complete checkout payments")
    old = incident("PAY", "Payment checkout unavailable",
                   "Payment transactions failed for all customers at checkout")
    unrelated = incident("PRINT", "Printer jam on floor three",
                         "Paper jam prevents printer from printing documents")
    matches = detector.find_duplicates(new, [unrelated, old])
    assert [match.incident_id for match in matches] == ["PAY"]
    assert matches[0].score >= 0.25
    assert "TF-IDF" in matches[0].reason


def test_ignores_self_and_closed_incidents():
    d = TfIdfDuplicateDetector()
    new = incident("X", "Payment checkout down", "Payment checkout unavailable")
    matches = d.find_duplicates(new, [new, incident("OLD", new.title, new.description, open=False)])
    assert matches == []


def test_empty_or_disjoint_terms_do_not_match():
    d = TfIdfDuplicateDetector(0)
    empty = incident("NEW", "the and or", "is it on")
    other = incident("A", "printer jam", "paper printing")
    assert d.find_duplicates(empty, [other]) == []
    assert d.find_duplicates(other, [empty]) == []
    d = TfIdfDuplicateDetector(0.25)
    assert d.find_duplicates(other, [incident("B", "laptop screen", "battery charger")]) == []


def test_identical_text_is_cosine_one_and_sorted_deterministically():
    d = TfIdfDuplicateDetector(0.25)
    new = incident("NEW", "network outage", "wifi internet down")
    matches = d.find_duplicates(new, [incident("Z", new.title, new.description),
                                      incident("A", new.title, new.description)])
    assert [(m.incident_id, m.score) for m in matches] == [("A", 1.0), ("Z", 1.0)]


@pytest.mark.parametrize("bad", [-0.1, 1.1])
def test_invalid_threshold_rejected(bad):
    with pytest.raises(ValueError):
        TfIdfDuplicateDetector(bad)


def test_end_to_end_related_incidents_use_tfidf(env):
    configure_member4(env.desk, webhook_url="")
    a = env.report_payment()
    printer = env.desk.report_incident(env.u("emp3"), IncidentRequest.builder(
        "Printer jam on floor three", "Paper jam makes the office printer unable to print"
    ).service("SVC-PRINT").build())
    match = env.desk.report_incident(env.u("emp2"), IncidentRequest.builder(
        "Payment transaction failing", "Payment transactions failing at checkout for our customers"
    ).service("SVC-PAY").build())
    assert a.incident_id in match.related_incidents
    assert match.incident_id in a.related_incidents
    assert printer.incident_id not in match.related_incidents
    with pytest.raises(DuplicateIncidentError):
        env.desk.report_incident(env.u("emp3"), IncidentRequest.builder(
            "Payment checkout failed", "Customers cannot complete the payment transaction at checkout"
        ).service("SVC-PAY").block_duplicates().build())
