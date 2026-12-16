"""Tests for the Researcher tool (fake index, no PDF or model needed)."""

import pytest

from app import search_docs
from app.documents import Chunk
from app.search import SearchHit


class FakeIndex:
    def search(self, question: str, top_k: int = 3) -> list[SearchHit]:
        chunk = Chunk(text="Refunds take 5 days.", source="policy.pdf", index=0, page_number=2)
        return [SearchHit(chunk=chunk, score=0.9)]


def test_returns_passages_with_source_and_page(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(search_docs, "_index_for", lambda path: FakeIndex())

    passages = search_docs.search_documents("How long do refunds take?")

    assert passages[0].source == "policy.pdf"
    assert passages[0].page_number == 2
    assert "5 days" in passages[0].text


def test_empty_question_is_rejected() -> None:
    with pytest.raises(ValueError, match="question"):
        search_docs.search_documents("   ")