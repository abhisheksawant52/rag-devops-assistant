"""A minimal JSON-backed, in-memory vector store and retriever."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from devops_assistant.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class VectorRecord:
    """A single chunk of text with its embedding and source metadata."""

    text: str
    embedding: list[float]
    source: str


@dataclass
class ScoredRecord:
    """A vector record paired with its similarity score for a query."""

    record: VectorRecord
    score: float


@dataclass
class VectorStore:
    """An in-memory vector store that can be persisted to/loaded from JSON.

    Args:
        path: Filesystem path used by :meth:`load` and :meth:`save`.
    """

    path: str
    records: list[VectorRecord] = field(default_factory=list)

    def add(self, records: list[VectorRecord]) -> None:
        """Append records to the store."""
        self.records.extend(records)

    def clear(self) -> None:
        """Remove all records from the store."""
        self.records = []

    def save(self) -> None:
        """Persist the store to ``path`` as JSON."""
        store_path = Path(self.path)
        store_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [
            {"text": r.text, "embedding": r.embedding, "source": r.source} for r in self.records
        ]
        store_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        logger.info("Persisted %d record(s) to %s", len(self.records), self.path)

    def load(self) -> None:
        """Load records from ``path`` if it exists, otherwise start empty."""
        store_path = Path(self.path)
        if not store_path.exists():
            logger.warning("Vector store file does not exist: %s", self.path)
            self.records = []
            return
        raw = json.loads(store_path.read_text(encoding="utf-8"))
        self.records = [
            VectorRecord(text=item["text"], embedding=item["embedding"], source=item["source"])
            for item in raw
        ]
        logger.info("Loaded %d record(s) from %s", len(self.records), self.path)

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[ScoredRecord]:
        """Return the ``top_k`` records most similar to ``query_embedding``.

        Args:
            query_embedding: Embedding vector for the query.
            top_k: Maximum number of results to return.

        Returns:
            Results sorted by descending cosine similarity.
        """
        if not self.records:
            return []

        query = np.asarray(query_embedding, dtype=float)
        scored = [
            ScoredRecord(record=record, score=_cosine_similarity(query, np.asarray(record.embedding, dtype=float)))
            for record in self.records
        ]
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors, guarding against zero norms."""
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))
