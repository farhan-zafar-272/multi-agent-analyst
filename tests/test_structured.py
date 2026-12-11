"""Tests for structured output parsing and retry (no real LLM calls)."""

from collections.abc import Callable

import pytest
from pydantic import ValidationError

from app import structured
from app.structured import (
    Person,
    StructuredOutputError,
    extract_json,
    parse_person,
)

VALID = '{"name": "Alice", "age": 27}'


def fake_llm_factory(
    answers: list[str],
) -> tuple[Callable[..., str], list[str]]:
    """Build a fake ask_llm that returns the given answers one by one."""
    prompts: list[str] = []
    replies = iter(answers)

    def fake_ask_llm(prompt: str, system: str = "") -> str:
        prompts.append(prompt)
        return next(replies)

    return fake_ask_llm, prompts


def test_extract_json_ignores_words_and_fences() -> None:
    text = "Sure! ```json\n" + VALID + "\n``` Hope it helps."

    assert extract_json(text) == VALID


def test_extract_json_without_braces_raises() -> None:
    with pytest.raises(ValueError, match="No JSON object"):
        extract_json("I am sorry, I cannot do that.")


def test_parse_person_valid() -> None:
    assert parse_person(VALID) == Person(name="Alice", age=27)


def test_parse_person_rejects_out_of_range_age() -> None:
    with pytest.raises(ValidationError):
        parse_person('{"name": "Alice", "age": 300}')


def test_ask_person_returns_on_first_valid_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake, prompts = fake_llm_factory([VALID])
    monkeypatch.setattr(structured, "ask_llm", fake)

    assert structured.ask_person("Invent a person.") == Person(name="Alice", age=27)
    assert len(prompts) == 1


def test_ask_person_retries_after_invalid_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake, prompts = fake_llm_factory(["not json", VALID])
    monkeypatch.setattr(structured, "ask_llm", fake)

    assert structured.ask_person("Invent a person.") == Person(name="Alice", age=27)
    assert len(prompts) == 2
    assert "previous answer was invalid" in prompts[1]


def test_ask_person_gives_up_after_max_attempts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake, prompts = fake_llm_factory(["bad", "bad", "bad"])
    monkeypatch.setattr(structured, "ask_llm", fake)

    with pytest.raises(StructuredOutputError, match="3 attempts"):
        structured.ask_person("Invent a person.", max_attempts=3)
    assert len(prompts) == 3
from app.llm import LLMError 
def test_ask_person_does_not_retry_on_llm_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []

    def fake_ask_llm(prompt: str, system: str = "") -> str:
        calls.append(prompt)
        raise LLMError("service down")

    monkeypatch.setattr(structured, "ask_llm", fake_ask_llm)

    with pytest.raises(LLMError):
        structured.ask_person("Invent a person.")
    assert len(calls) == 1