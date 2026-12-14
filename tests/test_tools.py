"""Tests for tool choice (no LLM calls)."""

import pytest
from pydantic import ValidationError

from app import tools


def test_parses_valid_tool_choice() -> None:
    assert tools.parse_tool_choice('{"tool": "sql"}').tool == "sql"


def test_extracts_json_from_extra_words() -> None:
    text = 'I think this is it: {"tool": "search"} Hope it helps.'

    assert tools.parse_tool_choice(text).tool == "search"


def test_unknown_tool_is_rejected() -> None:
    with pytest.raises(ValidationError):
        tools.parse_tool_choice('{"tool": "python"}')


def test_no_json_is_rejected() -> None:
    with pytest.raises(ValueError, match="No JSON"):
        tools.parse_tool_choice("I am not sure.")


def test_choose_tool_uses_fake_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tools, "ask_llm", lambda prompt, system: '{"tool": "sql"}')

    assert tools.choose_tool("Average sales per region?") == "sql"


def test_empty_question_is_rejected() -> None:
    with pytest.raises(ValueError, match="question"):
        tools.choose_tool("   ")