"""Simple data containers and text splitting used across the application."""

from dataclasses import dataclass

from app.pdf_reader import PageText


@dataclass(frozen=True)
class Chunk:
    """A piece of text taken from a source document."""

    text: str
    source: str
    index: int
    page_number: int = 1


def chunk_text(text: str, source: str, size: int = 200) -> list[Chunk]:
    """Split text into chunks of at most `size` characters."""
    if size <= 0:
        raise ValueError("size must be greater than 0")

    return [
        Chunk(text=text[start : start + size], source=source, index=position)
        for position, start in enumerate(range(0, len(text), size))
    ]


def chunk_pages(pages: list[PageText], source: str, size: int = 200) -> list[Chunk]:
    """Split each page separately, keeping the page number on every chunk."""
    chunks: list[Chunk] = []
    for page in pages:
        for piece in chunk_text(page.text, source=source, size=size):
            chunks.append(
                Chunk(
                    text=piece.text,
                    source=source,
                    index=len(chunks),
                    page_number=page.page_number,
                )
            )
    return chunks