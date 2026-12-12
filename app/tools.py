"""Agent tools. Each is its own observation so the trace tree shows retrieval/tool latency."""
import chromadb
import httpx
from langfuse import get_client, observe

from app.config import settings
from app.llm import openai_client

EMBED_MODEL = "text-embedding-3-small"


def _collection():
    return chromadb.PersistentClient(path=settings.chroma_path).get_or_create_collection("langfuse_docs")


@observe(as_type="embedding", name="embed-query")
def embed(text: str) -> list[float]:
    # Record the model on this observation. Usage/cost is left to the langfuse.openai wrapper's own child
    # observation, so cost is not counted twice.
    get_client().update_current_generation(model=EMBED_MODEL)
    return openai_client().embeddings.create(model=EMBED_MODEL, input=text).data[0].embedding


@observe(as_type="retriever", name="search_docs")
def search_docs(query: str, k: int = 5) -> list[dict]:
    res = _collection().query(query_embeddings=[embed(query)], n_results=k)
    return [
        {"source": m.get("source", ""), "text": d}
        for d, m in zip(res["documents"][0], res["metadatas"][0])
    ]


@observe(as_type="tool", name="search_github_issues")
def search_github_issues(query: str, k: int = 5) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    r = httpx.get(
        "https://api.github.com/search/issues",
        params={"q": f"repo:langfuse/langfuse {query}", "per_page": k},
        headers=headers,
        timeout=15,
    )
    r.raise_for_status()
    return [
        {"source": i["html_url"], "text": f"#{i['number']} {i['title']} [{i['state']}]\n{(i.get('body') or '')[:800]}"}
        for i in r.json().get("items", [])
    ]


@observe(as_type="tool", name="fetch_page")
def fetch_page(url: str) -> list[dict]:
    if not url.startswith("https://langfuse.com/"):
        return []
    r = httpx.get(url, timeout=15, follow_redirects=True)
    r.raise_for_status()
    return [{"source": url, "text": r.text[:4000]}]


TOOLS = {
    "search_docs": search_docs,
    "search_github_issues": search_github_issues,
    "fetch_page": fetch_page,
}
