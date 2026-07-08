# Configuration

All configuration is provided via environment variables (or a local `.env`
file, see `.env.example`). Settings are loaded and validated by
`devops_assistant.config.Settings`.

| Variable            | Default                  | Description                                                        |
| ------------------- | ------------------------ | -------------------------------------------------------------------- |
| `OPENAI_API_KEY`     | *(empty)*                | API key for OpenAI. When unset, embeddings and LLM calls use stubs.  |
| `LLM_MODEL`          | `gpt-4o`                 | Chat completion model used to generate answers.                     |
| `EMBEDDING_MODEL`    | `text-embedding-3-small` | Embedding model used to vectorize runbook chunks and questions.     |
| `RUNBOOKS_PATH`      | `./runbooks`             | Directory containing markdown runbooks to ingest.                   |
| `VECTOR_STORE_PATH`  | `./data/index.json`      | Path to the JSON file backing the vector store.                     |
| `CHUNK_SIZE`         | `800`                    | Maximum number of characters per text chunk during ingestion.       |
| `CHUNK_OVERLAP`      | `100`                    | Number of overlapping characters between consecutive chunks.        |
| `TOP_K`              | `5`                      | Default number of chunks retrieved per query.                       |
| `LOG_LEVEL`          | `INFO`                   | Root logging verbosity (e.g. `DEBUG`, `INFO`, `WARNING`).            |

## Notes

- Copy `.env.example` to `.env` and fill in real values for local
  development; `.env` is git-ignored.
- `OPENAI_API_KEY` should never be committed. In production, inject it via
  your platform's secret manager (e.g. Kubernetes Secret, environment
  injection from a vault) rather than baking it into the image.
- `CHUNK_OVERLAP` must be smaller than `CHUNK_SIZE`; this is validated at
  chunking time.
