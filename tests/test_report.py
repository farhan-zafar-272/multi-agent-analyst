"""Tests for the Report agent (fake LLM, no network)."""

import pytest

from app import report
from app.analyst import Finding


def ok_finding() -> Finding:
    return Finding(
        question="Which product earned the most revenue?",
        sql="SELECT product, SUM(quantity * unit_price) FROM sales GROUP BY product",
        rows=[("Laptop", 6000.0)],
    )


def failed_finding() -> Finding:
    return Finding(question="Delete all", sql=None, status="failed", error="not a SELECT")


def test_format_ok_finding_includes_rows() -> None:
    text = report.format_finding(ok_finding())

    assert "('Laptop', 6000.0)" in text
    assert "SELECT product" in text


def test_format_failed_finding_says_failed() -> None:
    assert "failed" in report.format_finding(failed_finding())


def test_report_prompt_contains_only_the_findings(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict = {}

    def fake_ask_llm(prompt: str, system: str, **kwargs) -> str:
        captured["prompt"] = prompt
        return "# Report\nLaptop earned the most."

    monkeypatch.setattr(report, "ask_llm", fake_ask_llm)

    text = report.write_report([ok_finding()])

    assert text.startswith("# Report")
    assert "('Laptop', 6000.0)" in captured["prompt"]


def test_empty_findings_are_rejected() -> None:
    with pytest.raises(ValueError, match="finding"):
        report.write_report([])