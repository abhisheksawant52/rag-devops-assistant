"""Pure functions for splitting text into overlapping chunks.

These functions have no I/O or side effects, which keeps them easy to unit
test and reuse from both the ingestion pipeline and ad-hoc tooling.
"""

from __future__ import annotations


def chunk_text(text: str, chunk_size: int = 800, chunk_overlap: int = 100) -> list[str]:
    """Split ``text`` into overlapping chunks of at most ``chunk_size`` characters.

    Args:
        text: The text to split.
        chunk_size: Maximum number of characters per chunk. Must be positive.
        chunk_overlap: Number of characters shared between consecutive
            chunks. Must be non-negative and smaller than ``chunk_size``.

    Returns:
        A list of chunks. Returns an empty list for blank input.

    Raises:
        ValueError: If ``chunk_size`` is not positive or ``chunk_overlap`` is
            negative or greater than or equal to ``chunk_size``.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size")

    normalized = text.strip()
    if not normalized:
        return []

    if len(normalized) <= chunk_size:
        return [normalized]

    chunks: list[str] = []
    step = chunk_size - chunk_overlap
    start = 0
    length = len(normalized)
    while start < length:
        end = min(start + chunk_size, length)
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == length:
            break
        start += step
    return chunks


def chunk_document(title: str, content: str, chunk_size: int = 800, chunk_overlap: int = 100) -> list[str]:
    """Chunk a document's content and prefix each chunk with its title.

    Prefixing with the title improves retrieval quality by keeping the
    source runbook's context attached to every chunk, even after the
    document has been split apart.

    Args:
        title: Title of the source document.
        content: Full text content of the document.
        chunk_size: Maximum number of characters per chunk.
        chunk_overlap: Number of overlapping characters between chunks.

    Returns:
        A list of chunk strings, each prefixed with ``"{title}: "``.
    """
    raw_chunks = chunk_text(content, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return [f"{title}: {chunk}" for chunk in raw_chunks]
