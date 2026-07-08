"""Unit tests for the pure chunking functions used during ingestion."""

from devops_assistant.chunking import chunk_document, chunk_text

SAMPLE_RUNBOOK = """# Service Restart Runbook

Step 1: Identify the affected service and confirm it is unhealthy via the
monitoring dashboard before taking any action.

Step 2: Drain traffic from the affected instance using the load balancer
console, then restart the service process.

Step 3: Verify the service reports healthy status and traffic has resumed
before closing the incident.
"""


def test_chunk_text_returns_single_chunk_for_short_text() -> None:
    chunks = chunk_text("short text", chunk_size=800, chunk_overlap=100)
    assert chunks == ["short text"]


def test_chunk_text_returns_empty_list_for_blank_text() -> None:
    assert chunk_text("   \n  ", chunk_size=800, chunk_overlap=100) == []


def test_chunk_text_splits_long_text_with_overlap() -> None:
    long_text = "A" * 50 + "B" * 50 + "C" * 50
    chunks = chunk_text(long_text, chunk_size=60, chunk_overlap=10)
    assert len(chunks) > 1
    # Every chunk must not exceed the requested chunk size.
    assert all(len(chunk) <= 60 for chunk in chunks)
    # Reassembling should still contain all distinct characters used.
    assert "A" in chunks[0]


def test_chunk_text_rejects_invalid_overlap() -> None:
    try:
        chunk_text("text", chunk_size=10, chunk_overlap=10)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for overlap >= chunk_size")


def test_chunk_document_prefixes_title_on_sample_runbook() -> None:
    chunks = chunk_document(
        title="Service Restart", content=SAMPLE_RUNBOOK, chunk_size=200, chunk_overlap=20
    )
    assert len(chunks) >= 1
    assert all(chunk.startswith("Service Restart: ") for chunk in chunks)
