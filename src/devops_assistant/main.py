"""FastAPI application entrypoint for RAG DevOps Assistant."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from devops_assistant.config import get_settings
from devops_assistant.logging_config import configure_logging, get_logger
from devops_assistant.service import RagService

configure_logging()
logger = get_logger(__name__)

app = FastAPI(title="RAG DevOps Assistant", version="0.1.0")

_settings = get_settings()
_service = RagService(_settings)


class QueryRequest(BaseModel):
    """Request body for the ``/query`` endpoint."""

    question: str
    top_k: int | None = None


class QueryResponse(BaseModel):
    """Response body for the ``/query`` endpoint."""

    answer: str
    sources: list[str]


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe endpoint."""
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    """Readiness probe endpoint."""
    return {"status": "ready" if _service.is_ready() else "not-ready"}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    """Answer a DevOps question using retrieval-augmented generation."""
    result = _service.answer(question=request.question, top_k=request.top_k)
    return QueryResponse(answer=result.answer, sources=result.sources)
