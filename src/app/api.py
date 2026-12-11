"""HTTP API of the application."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.config import settings
from app.documents import chunk_text

app = FastAPI(title="AI Project Template", version="0.1.0")


class ChunkRequest(BaseModel):
    """Input of the /chunk endpoint."""

    text: str = Field(min_length=1)
    source: str = "api"
    size: int = Field(default=200, gt=0, le=5000)


class ChunkResponse(BaseModel):
    """One chunk returned by the API."""

    index: int
    source: str
    text: str


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service is running."""
    return {"status": "ok", "environment": settings.app_env}


@app.post("/chunk")
def create_chunks(request: ChunkRequest) -> list[ChunkResponse]:
    """Split text into chunks."""
    chunks = chunk_text(request.text, source=request.source, size=request.size)
    return [
        ChunkResponse(index=item.index, source=item.source, text=item.text)
        for item in chunks
    ]