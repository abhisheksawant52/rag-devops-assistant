# Architecture

## Overview

RAG DevOps Assistant is a retrieval-augmented generation (RAG) service that
answers DevOps and on-call questions using your own runbooks, playbooks, and
operational documentation. It combines a lightweight ingestion pipeline with
a FastAPI query API.

## Components

- **`loader.RunbookLoader`** — reads markdown files from `RUNBOOKS_PATH` and
  produces `RunbookDocument` objects (path, title, content).
- **`chunking`** — pure functions (`chunk_text`, `chunk_document`) that split
  document text into overlapping chunks sized by `CHUNK_SIZE` /
  `CHUNK_OVERLAP`. No I/O, fully unit-testable.
- **`embeddings.Embeddings`** — wraps the OpenAI embeddings API
  (`EMBEDDING_MODEL`). Falls back to a deterministic local stub vector when
  `OPENAI_API_KEY` is unset, so the pipeline remains runnable in dev/test.
- **`retriever.VectorStore`** — an in-memory list of `VectorRecord` (text,
  embedding, source) that can be persisted to and loaded from a JSON file at
  `VECTOR_STORE_PATH`. Similarity search uses cosine similarity.
- **`ingestion.IngestionPipeline`** — wires loader -> chunking -> embeddings
  -> vector store together and persists the resulting index to disk.
- **`llm.ChatLLM`** — wraps OpenAI chat completions (`LLM_MODEL`) with a
  system prompt that instructs the model to answer only from supplied
  runbook context. Falls back to a stub answer when unconfigured.
- **`service.RagService`** — orchestrates retrieval (embed question, search
  vector store) and generation (call `ChatLLM` with retrieved context),
  returning an answer plus the runbook sources used.
- **`main`** — FastAPI app exposing `/health`, `/ready`, and `/query`.

## Ingestion flow

```mermaid
flowchart LR
    A[runbooks/*.md] --> B[RunbookLoader]
    B --> C[chunking]
    C --> D[embeddings]
    D --> E[(vector store / index.json)]
```

Ingestion is triggered by running `IngestionPipeline.run()` (e.g. via a
one-off script or scheduled job), which reads every markdown file under
`RUNBOOKS_PATH`, splits it into overlapping chunks, embeds each chunk, and
persists the resulting vectors to `VECTOR_STORE_PATH`.

## Request flow

```mermaid
flowchart LR
    U[User / on-call] --> API[FastAPI API]
    API --> R[Retriever]
    R --> L[LLM]
    L --> AN[Answer with runbook citations]
```

1. A client sends `POST /query` with a `question`.
2. `RagService` embeds the question and searches the vector store for the
   `TOP_K` most similar chunks.
3. The retrieved chunks are assembled into a context block and passed to
   `ChatLLM` along with the question.
4. The generated answer is returned together with the distinct runbook file
   paths (`sources`) that contributed context, so on-call engineers can jump
   straight to the relevant runbook.

## Operational notes

- The service degrades gracefully without `OPENAI_API_KEY`: embeddings and
  chat completions are replaced by deterministic stubs so `/health`,
  `/ready`, and `/query` remain exercisable in CI and local development.
- The vector store is a simple JSON file, suitable for small-to-medium
  runbook collections. Swapping in a dedicated vector database is a matter
  of reimplementing `VectorStore` behind the same interface.
