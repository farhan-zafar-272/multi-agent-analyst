"""Tests for the Analyst loop (fake SQL writer, real SQLite)."""

from pathlib import Path

from app import analyst
from app.sales_data import create_sales_db

SCHEMA = "sales(region TEXT, product TEXT, quantity INTEGER, unit_price REAL)"


def test_good_query_succeeds_first_try(tmp_path: Path, monkeypatch) -> None:
    db = create_sales_db(tmp_path / "sales.db")
    monkeypatch.setattr(analyst, "write_sql", lambda q, s: "SELECT region FROM sales ORDER BY region")

    finding = analyst.analyze_sales("Which regions?", SCHEMA, db)

    assert finding.status == "ok"
    assert finding.rows[0] == ("East",)


def test_retry_fixes_a_bad_query(tmp_path: Path, monkeypatch) -> None:
    db = create_sales_db(tmp_path / "sales.db")
    answers = iter(["SELECT nope FROM sales", "SELECT COUNT(*) FROM sales"])
    monkeypatch.setattr(analyst, "write_sql", lambda q, s: next(answers))

    finding = analyst.analyze_sales("How many rows?", SCHEMA, db)

    assert finding.status == "ok"
    assert finding.rows == [(5,)]


def test_gives_up_after_max_attempts(tmp_path: Path, monkeypatch) -> None:
    db = create_sales_db(tmp_path / "sales.db")
    monkeypatch.setattr(analyst, "write_sql", lambda q, s: "DELETE FROM sales")

    finding = analyst.analyze_sales("Delete everything", SCHEMA, db)

    assert finding.status == "failed"
    assert finding.error is not None
    assert finding.rows == []