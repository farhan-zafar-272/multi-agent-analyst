"""Researcher tool: find the PDF passages that best match a question."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.documents import chunk_pages
from app.pdf_reader import read_pdf_pages
from app.search import VectorIndex

DEFAULT_PDF = Path("data/refund_policy.pdf")


@dataclass(frozen=True)
class Passage:
    """A piece of a document that matched the question."""

    source: str
    page_number: int
    text: str


@lru_cache(maxsize=4)
def _index_for(pdf_path: str) -> VectorIndex:
    """Build the index once per PDF and reuse it."""
    pages = read_pdf_pages(pdf_path)
    chunks = chunk_pages(pages, source=Path(pdf_path).name, size=300)
    return VectorIndex(chunks)


def search_documents(
    question: str, pdf_path: str | Path = DEFAULT_PDF, top_k: int = 3
) -> list[Passage]:
    """Return the top_k passages most similar to the question."""
    if not question.strip():
        raise ValueError("question must not be empty")

    hits = _index_for(str(pdf_path)).search(question, top_k=top_k)
    return [
        Passage(source=h.chunk.source, page_number=h.chunk.page_number, text=h.chunk.text)
        for h in hits
    ]