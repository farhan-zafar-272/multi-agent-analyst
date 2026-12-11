"""Tests for the LLM client (no real network calls)."""

import pytest
import requests

from app import llm
from app.config import settings


class FakeResponse:
    """Minimal stand-in for requests.Response."""

    def __init__(
        self, status_code: int, data: dict | None = None, text: str = ""
    ) -> None:
        self.status_code = status_code
        self._data = data or {}
        self.text = text

    def json(self) -> dict:
        return self._data


@pytest.fixture(autouse=True)
def configured_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Give every test fake LLM settings, so no real key is needed."""
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    monkeypatch.setattr(settings, "llm_base_url", "https://example.test/v1")
    monkeypatch.setattr(settings, "llm_model", "test-model")


def test_returns_answer_and_sends_expected_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict = {}

    def fake_post(url: str, json: dict, headers: dict, timeout: int) -> FakeResponse:
        captured["url"] = url
        captured["json"] = json
        captured["headers"] = headers
        body = {"choices": [{"message": {"content": "Hello"}}], "usage": {}}
        return FakeResponse(200, body)

    monkeypatch.setattr(llm.requests, "post", fake_post)

    assert llm.ask_llm("Hi") == "Hello"
    assert captured["url"] == "https://example.test/v1/chat/completions"
    assert captured["json"]["model"] == "test-model"
    assert captured["json"]["messages"][-1] == {"role": "user", "content": "Hi"}
    assert captured["headers"]["Authorization"] == "Bearer test-key"


def test_service_error_becomes_llm_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_post(url: str, json: dict, headers: dict, timeout: int) -> FakeResponse:
        return FakeResponse(401, text="invalid api key")

    monkeypatch.setattr(llm.requests, "post", fake_post)

    with pytest.raises(llm.LLMError, match="401"):
        llm.ask_llm("Hi")


def test_network_error_becomes_llm_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_post(url: str, json: dict, headers: dict, timeout: int) -> FakeResponse:
        raise requests.ConnectionError("network down")

    monkeypatch.setattr(llm.requests, "post", fake_post)

    with pytest.raises(llm.LLMError, match="Could not reach"):
        llm.ask_llm("Hi")