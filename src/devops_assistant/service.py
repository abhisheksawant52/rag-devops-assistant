"""Orchestration of retrieval and generation for the RAG DevOps Assistant."""

from __future__ import annotations

from dataclasses import dataclass

from devops_assistant.config import Settings
from devops_assistant.embeddings import Embeddings
from devops_assistant.llm import ChatLLM
from devops_assistant.logging_config import get_logger
from devops_assistant.retriever import VectorStore

logger = get_logger(__name__)


@dataclass
class RagAnswer:
    """The result of answering a question via retrieval-augmented generation.

    Attributes:
        answer: The generated answer text.
        sources: Runbook file paths that were used as supporting context.
    """

    answer: str
    sources: list[str]


class RagService:
    """Orchestrates retrieval and generation to answer DevOps questions.

    Args:
        settings: Application settings.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.embeddings = Embeddings(api_key=settings.openai_api_key, model=settings.embedding_model)
        self.llm = ChatLLM(api_key=settings.openai_api_key, model=settings.llm_model)
        self._store: VectorStore | None = None

    def _get_store(self) -> VectorStore:
        """Lazily load the vector store from disk on first use."""
        if self._store is None:
            store = VectorStore(path=self.settings.vector_store_path)
            store.load()
            self._store = store
        return self._store

    def is_ready(self) -> bool:
        """Return True if the service has enough configuration to operate.

        The service can run in a degraded "stub" mode without an API key,
        so readiness here only checks that a vector store path is
        configured, not that credentials are present.
        """
        return bool(self.settings.vector_store_path)

    def answer(self, question: str, top_k: int | None = None) -> RagAnswer:
        """Answer a question using retrieved runbook context.

        Args:
            question: The user's natural-language question.
            top_k: Number of chunks to retrieve; defaults to
                ``settings.top_k`` when omitted.

        Returns:
            A :class:`RagAnswer` containing the answer text and the runbook
            sources that were cited.
        """
        effective_top_k = top_k if top_k is not None else self.settings.top_k

        store = self._get_store()
        query_embedding = self.embeddings.embed([question])[0]
        results = store.search(query_embedding, top_k=effective_top_k)

        context = "\n\n".join(result.record.text for result in results)
        sources = sorted({result.record.source for result in results})

        answer_text = self.llm.complete(question=question, context=context)
        logger.info("Answered question with %d source(s)", len(sources))
        return RagAnswer(answer=answer_text, sources=sources)
