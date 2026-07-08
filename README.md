# RAG DevOps Assistant

Retrieval-augmented assistant that answers DevOps and runbook questions from your ingested runbooks, playbooks, and operational docs.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/rag-devops-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/rag-devops-assistant/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Overview

On-call engineers spend a disproportionate amount of time hunting through
wikis, chat history, and half-remembered runbooks during an incident. RAG
DevOps Assistant closes that gap: it ingests your markdown runbooks and
playbooks, indexes them as embeddings, and exposes a simple HTTP API that
answers operational questions grounded in that content — with citations back
to the source runbook so nothing is taken on faith.

The service is intentionally small and dependency-light. It ships with a
JSON-backed vector store instead of a full vector database, and it degrades
gracefully into a deterministic "stub" mode when no OpenAI API key is
configured, so the whole pipeline (ingestion, retrieval, API) remains
exercisable in local development and CI without network access.

This is not a replacement for your incident process — it is a fast,
citation-backed lookup layer on top of the runbooks your team already
maintains.

## Architecture

```mermaid
flowchart LR
    subgraph Ingestion
        RB[runbooks/*.md] --> RL[RunbookLoader]
        RL --> CH[chunking]
        CH --> EMB[embeddings]
        EMB --> VS[(vector store / index.json)]
    end

    subgraph Query
        U[User / on-call] --> API[FastAPI API]
        API --> RET[Retriever]
        RET --> VS
        RET --> LLM[LLM]
        LLM --> ANS[Answer with runbook citations]
    end
```

**Components**

- `loader.py` — `RunbookLoader` reads markdown runbooks from `RUNBOOKS_PATH`.
- `chunking.py` — pure, dependency-free overlapping-chunk functions.
- `embeddings.py` — `Embeddings` wraps the OpenAI embeddings API (lazy client, stub fallback).
- `retriever.py` — `VectorStore` is a JSON-backed, in-memory vector store with cosine similarity search.
- `ingestion.py` — `IngestionPipeline` wires load -> chunk -> embed -> persist.
- `llm.py` — `ChatLLM` wraps OpenAI chat completions (lazy client, stub fallback).
- `service.py` — `RagService` orchestrates retrieval + generation and returns answers with sources.
- `main.py` — FastAPI app exposing `/health`, `/ready`, and `/query`.

## Features

- Markdown-native ingestion — point `RUNBOOKS_PATH` at any directory of `.md` runbooks.
- Deterministic overlapping chunking with configurable size/overlap.
- Cosine-similarity retrieval over a simple, inspectable JSON index.
- Every answer includes `sources`: the runbook file paths that were cited.
- Works without an API key via deterministic stubs, ideal for CI and local dev.
- Container-ready: multi-stage Dockerfile, non-root user, health check, Kubernetes manifests.

## Tech Stack

- **Python 3.11+**, **FastAPI**, **Pydantic v2** / **pydantic-settings**
- **OpenAI API** for embeddings (`text-embedding-3-small`) and chat completion (`gpt-4o`)
- **NumPy** for cosine similarity
- **Uvicorn** ASGI server
- **pytest**, **ruff**, **black**, **pre-commit** for quality gates
- **Docker** and **Kubernetes** for packaging and deployment

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- `pip`
- (Optional) An OpenAI API key for real embeddings/completions — otherwise
  the service runs in stub mode.

### Install

```bash
make install
```

### Configure

```bash
cp .env.example .env
# edit .env and set OPENAI_API_KEY if you want real embeddings/answers
```

### Run

```bash
make run
```

The API is now available at `http://localhost:8000`. Try:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I restart a service safely?"}'
```

## Project Structure

```
.
├── src/devops_assistant/
│   ├── __init__.py
│   ├── config.py          # pydantic-settings Settings + get_settings()
│   ├── logging_config.py  # logging setup
│   ├── loader.py          # RunbookLoader
│   ├── chunking.py        # pure chunking functions
│   ├── embeddings.py      # Embeddings (OpenAI, lazy client)
│   ├── retriever.py       # VectorStore + cosine similarity search
│   ├── ingestion.py       # IngestionPipeline
│   ├── llm.py             # ChatLLM (OpenAI, lazy client)
│   ├── service.py         # RagService orchestration
│   └── main.py            # FastAPI app
├── runbooks/               # example runbooks used for ingestion
│   ├── service-restart.md
│   └── incident-response.md
├── tests/
│   ├── test_health.py
│   └── test_service.py
├── docs/
│   ├── architecture.md
│   └── configuration.md
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── Dockerfile
├── Makefile
└── pyproject.toml
```

## Configuration

All settings are environment variables, loadable from `.env` (see
`.env.example`). Full details in [`docs/configuration.md`](docs/configuration.md).

| Variable            | Default                  | Description                                   |
| ------------------- | ------------------------ | ---------------------------------------------- |
| `OPENAI_API_KEY`    | *(empty)*                | OpenAI API key; empty enables stub mode.       |
| `LLM_MODEL`         | `gpt-4o`                 | Chat completion model.                         |
| `EMBEDDING_MODEL`   | `text-embedding-3-small` | Embedding model.                               |
| `RUNBOOKS_PATH`     | `./runbooks`             | Directory of markdown runbooks to ingest.      |
| `VECTOR_STORE_PATH` | `./data/index.json`      | JSON file backing the vector store.            |
| `CHUNK_SIZE`        | `800`                    | Max characters per chunk.                      |
| `CHUNK_OVERLAP`     | `100`                    | Overlap characters between chunks.             |
| `TOP_K`             | `5`                      | Default chunks retrieved per query.            |
| `LOG_LEVEL`         | `INFO`                   | Root logging verbosity.                        |

## Deployment

### Docker

```bash
make docker
docker run --rm -p 8000:8000 --env-file .env rag-devops-assistant:latest
```

The image is a non-root, multi-stage build (`Dockerfile`) with a built-in
`HEALTHCHECK` against `/health`.

### Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

The `Deployment` runs as non-root with resource requests/limits and wires
liveness (`/health`) and readiness (`/ready`) probes; the `Service` exposes
port 80 to container port 8000 under the name `rag-devops-assistant`.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for
development setup, coding standards, and the pull request process.

## Security

Please see [SECURITY.md](SECURITY.md) for how to report vulnerabilities.

## License

Licensed under the [MIT License](LICENSE).
