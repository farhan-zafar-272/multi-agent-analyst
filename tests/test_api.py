"""Tests for the HTTP API."""

from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chunk_splits_text() -> None:
    response = client.post(
        "/chunk",
        json={"text": "abcdefghij", "source": "demo", "size": 4},
    )

    assert response.status_code == 200
    texts = [item["text"] for item in response.json()]
    assert texts == ["abcd", "efgh", "ij"]


def test_chunk_rejects_zero_size() -> None:
    response = client.post("/chunk", json={"text": "abc", "size": 0})

    assert response.status_code == 422


def test_chunk_rejects_empty_text() -> None:
    response = client.post("/chunk", json={"text": "", "size": 4})

    assert response.status_code == 422


def test_chunk_rejects_too_large_size() -> None:
    response = client.post("/chunk", json={"text": "abc", "size": 9999})

    assert response.status_code == 422