"""Tests for SQL writing (fake LLM, no network)."""

import pytest

from app import sql_writer

SCHEMA = "sales(region TEXT, product TEXT, quantity INTEGER, unit_price REAL)"


def test_parses_sql_from_json() -> None:
    text = 'Here you go: {"sql": "SELECT region FROM sales"} Done.'

    assert sql_writer.parse_sql_answer(text) == "SELECT region FROM sales"


def test_no_json_is_rejected() -> None:
    with pytest.raises(ValueError, match="No JSON"):
        sql_writer.parse_sql_answer("I cannot help with that.")


def test_write_sql_sends_schema_and_question(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict = {}

    def fake_ask_llm(prompt: str, system: str) -> str:
        captured["prompt"] = prompt
        return '{"sql": "SELECT SUM(quantity) FROM sales"}'

    monkeypatch.setattr(sql_writer, "ask_llm", fake_ask_llm)

    sql = sql_writer.write_sql("How many units sold?", SCHEMA)

    assert sql == "SELECT SUM(quantity) FROM sales"
    assert SCHEMA in captured["prompt"]
    assert "How many units sold?" in captured["prompt"]


def test_empty_question_is_rejected() -> None:
    with pytest.raises(ValueError, match="question"):
        sql_writer.write_sql("   ", SCHEMA)