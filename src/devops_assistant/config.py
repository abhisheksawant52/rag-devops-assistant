"""Application configuration for RAG DevOps Assistant.

Settings are sourced from environment variables (and an optional ``.env``
file) via pydantic-settings. Use :func:`get_settings` to obtain a cached
singleton instance rather than instantiating :class:`Settings` directly.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings.

    Attributes:
        openai_api_key: API key used to authenticate with the OpenAI API.
        llm_model: Chat completion model used to generate answers.
        embedding_model: Embedding model used to vectorize text.
        runbooks_path: Directory containing markdown runbooks to ingest.
        vector_store_path: Path to the JSON file backing the vector store.
        chunk_size: Maximum number of characters per text chunk.
        chunk_overlap: Number of overlapping characters between chunks.
        top_k: Default number of chunks to retrieve per query.
        log_level: Logging verbosity (e.g. "INFO", "DEBUG").
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    llm_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"
    runbooks_path: str = "./runbooks"
    vector_store_path: str = "./data/index.json"
    chunk_size: int = 800
    chunk_overlap: int = 100
    top_k: int = 5
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance."""
    return Settings()
