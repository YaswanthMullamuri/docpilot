# DocPilot

Agentic RAG assistant over the Langfuse docs and GitHub issues. Purpose: exercise the Langfuse platform end to end (to find bugs/docs gaps for open-source contributions) and serve as a portfolio project. Log findings in `FINDINGS.md`.

## Flow
Streamlit UI (`ui/streamlit_app.py`) -> FastAPI (`app/api.py`: `/chat`, `/feedback`, `/health`) -> `app/agent.py`: router (cheap model) picks tools -> `app/tools.py` (`search_docs` via Chroma, `search_github_issues`, `fetch_page`) -> answer model writes a cited answer. Everything is traced to Langfuse.

## Key files
- `app/tracing.py`: Langfuse client, PII masking (emails, API keys), Anthropic OpenTelemetry instrumentation
- `app/llm.py`: OpenAI (via `langfuse.openai` wrapper) and Anthropic (via OTel); clients are lazy so imports work without keys
- `app/prompts.py`: prompts from Langfuse prompt management, with local fallbacks
- `ingest/ingest_docs.py`: clones langfuse-docs into `data/`, indexes `content/{docs,self-hosting,faq,integrations}` into `chroma_db/`
- `scripts/bootstrap_prompts.py`, `evals/seed_dataset.py`, `evals/run_experiment.py`

## Commands (run from `docpilot/`)
```
uv sync
uv run python ingest/ingest_docs.py          # once; paid (OpenAI embeddings, ~2 cents)
uv run python scripts/bootstrap_prompts.py   # once; don't repeat (creates duplicate prompt versions)
uv run uvicorn app.api:app --reload
uv run streamlit run ui/streamlit_app.py
```
Use `uv run` / `uv add`, not pip. Commit `uv.lock`.

## Rules from the user
- Never read, print or edit `.env` (blocked in `.claude/settings.json`). Check config with `/health` or names-only listings.
- Do not run paid steps (ingest, experiments, live LLM calls) without asking first. Give the command instead.
- Don't make code changes that weren't asked for; the user has reverted unrequested ones before.

## Decisions and gotchas
- Models: router `gpt-4o-mini`; answer default `claude-haiku-5-5`; embeddings `text-embedding-3-small`. `ANSWER_MODEL` / `ROUTER_MODEL` in `.env` override defaults. Prices were not verified.
- Embeddings always need `OPENAI_API_KEY`, even if answering with Claude (docs search + ingest).
- Langfuse region is US: `LANGFUSE_BASE_URL=https://us.cloud.langfuse.com`. `LANGFUSE_HOST` is deprecated in SDK 5.x; environment comes from `APP_ENV`.
- The Streamlit dropdown always sends a model, so it overrides `ANSWER_MODEL` from `.env`.
- Python is pinned to 3.13 (`.python-version`). The system Python became 3.15, which breaks `onnxruntime` (a chromadb dependency with no 3.15 wheels yet). If `uv sync` fails with a wheel/ABI error, check the pin first.
- The langfuse-docs repo keeps pages in `content/`, not `pages/`. The clone in `data/` is 600+ MB and git-ignored.
- Retrieval ranking is imperfect (a Langflow page outranked the self-hosting page in one test).

## Open work
- `embed()` in `app/tools.py` doesn't record the model on its Langfuse observation, so embedding cost/model is missing in traces.
- Dataset has 3 sample items; needs ~30 verified Q&A pairs, then run experiments and put results in the README.
- Set up in the Langfuse UI: LLM-as-a-judge evaluators, annotation queue, dashboards; also try the self-hosted compose (`docker/langfuse/`, replace every `# CHANGEME` secret first).
- Not a git repo yet; no tests; README needs screenshots and a trade-offs section.
