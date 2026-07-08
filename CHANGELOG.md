# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- Initial FastAPI RAG service with `/health`, `/ready`, and `/query` endpoints.
- Domain modules: `loader` (runbook loading), `chunking` (overlapping text chunking),
  `embeddings` (OpenAI embedding client), `retriever` (JSON-backed vector store),
  `ingestion` (load-chunk-embed-persist pipeline), `llm` (chat completion wrapper),
  and `service` (RAG orchestration with runbook citations).
- Example runbooks under `runbooks/` for ingestion and local testing.
- Dockerfile, Kubernetes manifests, tests, and documentation.
- Open-source hygiene: LICENSE, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, CI, pre-commit.
