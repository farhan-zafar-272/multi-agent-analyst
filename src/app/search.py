"""Keep chunk embeddings in memory and find the chunks closest to a question."""

from dataclasses import dataclass

from app.documents import Chunk
from app.embeddings import cosine_similarity, embed_texts


@dataclass(frozen=True)
class SearchHit:
    """One chunk found by a search, with its similarity score."""

    chunk: Chunk
    score: float


class VectorIndex:
    """A small in-memory index: one vector per chunk."""

    def __init__(self, chunks: list[Chunk]) -> None:
        self._chunks = chunks
        self._vectors = embed_texts([chunk.text for chunk in chunks])

    def search(self, question: str, top_k: int = 3) -> list[SearchHit]:
        """Return the top_k chunks most similar to the question."""
        if not question.strip():
            raise ValueError("question must not be empty")
        if top_k <= 0:
            raise ValueError("top_k must be greater than 0")

        query_vector = embed_texts([question])[0]
        hits = [
            SearchHit(chunk=chunk, score=cosine_similarity(query_vector, vector))
            for chunk, vector in zip(self._chunks, self._vectors)
        ]
        hits.sort(key=lambda hit: hit.score, reverse=True)
        return hits[:top_k]