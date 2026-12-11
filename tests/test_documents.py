"""Tests for document chunking."""

import pytest

from app.documents import Chunk, chunk_text


def test_splits_text_into_chunks() -> None:
    chunks = chunk_text("abcdef", source="demo.txt", size=4)

    assert [chunk.text for chunk in chunks] == ["abcd", "ef"]
    assert [chunk.index for chunk in chunks] == [0, 1]


def test_empty_text_gives_no_chunks() -> None:
    assert chunk_text("", source="demo.txt") == []


def test_chunk_is_immutable() -> None:
    chunk = Chunk(text="hello", source="demo.txt", index=0)

    with pytest.raises(AttributeError):
        chunk.text = "changed"


def test_invalid_size_is_rejected() -> None:
    with pytest.raises(ValueError):
        chunk_text("abc", source="demo.txt", size=0)