"""Tests for the supervisor graph (fake router and agents, no network)."""

import pytest

from app import supervisor
from app.analyst import Finding
from app.search_docs import Passage

SCHEMA = "sales(region TEXT, product TEXT, quantity INTEGER, unit_price REAL)"


def _passages() -> list[Passage]:
    return [Passage(source="policy.pdf", page_number=1, text="14 days")]


def no_sql(*args, **kwargs):
    raise AssertionError("analyst must not run for this question")


def no_search(*args, **kwargs):
    raise AssertionError("researcher must not run for this question")


def test_document_question_goes_to_researcher(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(supervisor, "choose_tool", lambda q: "search")
    monkeypatch.setattr(supervisor, "search_documents", lambda q: _passages())
    monkeypatch.setattr(supervisor, "analyze_sales", no_sql)
    monkeypatch.setattr(supervisor, "write_report", lambda findings: "REPORT")

    state = supervisor.run_supervisor("How many days?", SCHEMA, "unused.db")

    assert state["report"] == "REPORT"
    assert state["findings"][0].rows[0][0] == "policy.pdf"


def test_sales_question_goes_to_analyst(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(supervisor, "choose_tool", lambda q: "sql")
    monkeypatch.setattr(supervisor, "search_documents", no_search)
    monkeypatch.setattr(
        supervisor,
        "analyze_sales",
        lambda question, schema, db: Finding(question=question, sql="SELECT 1", rows=[(1,)]),
    )
    monkeypatch.setattr(supervisor, "write_report", lambda findings: "REPORT")

    state = supervisor.run_supervisor("Total sales?", SCHEMA, "unused.db")

    assert state["report"] == "REPORT"
    assert state["findings"][0].sql == "SELECT 1"


def test_routing_failure_ends_without_agents(monkeypatch: pytest.MonkeyPatch) -> None:
    def broken_router(q: str) -> str:
        raise ValueError("No JSON object found in the model answer")

    monkeypatch.setattr(supervisor, "choose_tool", broken_router)
    monkeypatch.setattr(supervisor, "search_documents", no_search)
    monkeypatch.setattr(supervisor, "analyze_sales", no_sql)

    state = supervisor.run_supervisor("Anything", SCHEMA, "unused.db")

    assert state["findings"] == []
    assert state["report"].startswith("Routing failed")