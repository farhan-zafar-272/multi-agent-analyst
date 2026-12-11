"""Simple data containers used across the application."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    """A piece of text taken from a source document."""

    text: str
    source: str
    index: int


def chunk_text(text: str, source: str, size: int = 200) -> list[Chunk]:
    """Split text into chunks of at most `size` characters."""
    if size <= 0:
        raise ValueError("size must be greater than 0")

    return [
        Chunk(text=text[start : start + size], source=source, index=position)
        for position, start in enumerate(range(0, len(text), size))
    ]