"""Ingestion pipeline: load runbooks, chunk them, embed, and persist."""

from __future__ import annotations

from devops_assistant.chunking import chunk_document
from devops_assistant.config import Settings
from devops_assistant.embeddings import Embeddings
from devops_assistant.loader import RunbookLoader
from devops_assistant.logging_config import get_logger
from devops_assistant.retriever import VectorRecord, VectorStore

logger = get_logger(__name__)


class IngestionPipeline:
    """Runs the load -> chunk -> embed -> persist pipeline for runbooks.

    Args:
        settings: Application settings controlling paths, chunking, and
            the embedding model.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.loader = RunbookLoader(settings.runbooks_path)
        self.embeddings = Embeddings(api_key=settings.openai_api_key, model=settings.embedding_model)

    def run(self) -> VectorStore:
        """Execute the ingestion pipeline end-to-end.

        Returns:
            The populated and persisted :class:`VectorStore`.
        """
        documents = self.loader.load_all()
        store = VectorStore(path=self.settings.vector_store_path)
        store.clear()

        for document in documents:
            chunks = chunk_document(
                title=document.title,
                content=document.content,
                chunk_size=self.settings.chunk_size,
                chunk_overlap=self.settings.chunk_overlap,
            )
            if not chunks:
                continue
            vectors = self.embeddings.embed(chunks)
            records = [
                VectorRecord(text=chunk, embedding=vector, source=document.path)
                for chunk, vector in zip(chunks, vectors, strict=True)
            ]
            store.add(records)

        store.save()
        logger.info(
            "Ingestion complete: %d document(s), %d chunk(s)", len(documents), len(store.records)
        )
        return store
