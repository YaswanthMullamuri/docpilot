# DocPilot

Agentic RAG assistant over the Langfuse docs and GitHub issues. It is built to exercise the Langfuse platform end to end.

Flow: Streamlit UI -> FastAPI `/chat` -> router (cheap model) -> tools (docs vector search, GitHub issues, page fetch) -> answerer (Claude or GPT). Every step is traced.

## Setup
```bash
uv sync
cp .env.example .env        # fill in Langfuse, OpenAI, Anthropic keys
uv run python ingest/ingest_docs.py            # builds the Chroma index (uses OpenAI embeddings)
uv run python scripts/bootstrap_prompts.py     # creates prompts in Langfuse
uv run uvicorn app.api:app --reload            # API on :8000
uv run streamlit run ui/streamlit_app.py       # UI on :8501
```

## Self-hosted Langfuse
Edit every `# CHANGEME` secret in `docker/langfuse/docker-compose.yml`, then `docker compose up -d` in that folder. Open http://localhost:3000, create a project, and put its keys and `LANGFUSE_BASE_URL=http://localhost:3000` in `.env`.

## Evals
```bash
uv run python evals/seed_dataset.py && uv run python evals/run_experiment.py
```

See `FINDINGS.md` for issues found while testing Langfuse.
