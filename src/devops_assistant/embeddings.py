"""Text embedding generation backed by the OpenAI API."""

from __future__ import annotations

import hashlib

from devops_assistant.logging_config import get_logger

logger = get_logger(__name__)

_STUB_EMBEDDING_DIM = 32


class Embeddings:
    """Generates vector embeddings for text using OpenAI's embeddings API.

    The underlying OpenAI client is created lazily on first use so that
    importing this module (and constructing this class) never performs
    network I/O or requires an API key.

    Args:
        api_key: OpenAI API key. If empty, :meth:`embed` falls back to a
            deterministic local stub so the rest of the pipeline remains
            testable without network access or credentials.
        model: Embedding model name.
    """

    def __init__(self, api_key: str, model: str) -> None:
        self.api_key = api_key
        self.model = model
        self._client = None

    def _get_client(self):
        """Lazily construct and cache the OpenAI client."""
        if self._client is None:
            from openai import OpenAI

            self._client = OpenAI(api_key=self.api_key)
        return self._client

    def is_configured(self) -> bool:
        """Return True if an API key has been provided."""
        return bool(self.api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of texts.

        Args:
            texts: Texts to embed.

        Returns:
            One embedding vector per input text, in the same order.
        """
        if not texts:
            return []
        if not self.is_configured():
            logger.warning("OPENAI_API_KEY not set; returning stub embeddings")
            return [self._stub_embedding(text) for text in texts]

        client = self._get_client()
        response = client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in response.data]

    @staticmethod
    def _stub_embedding(text: str) -> list[float]:
        """Deterministically derive a small pseudo-embedding from text.

        This keeps the retrieval pipeline exercisable without an API key by
        producing stable, reproducible vectors from a hash of the input.
        """
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return [byte / 255.0 for byte in digest[:_STUB_EMBEDDING_DIM]]
