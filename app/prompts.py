"""Prompt management: fetch from Langfuse with local fallbacks so the app works offline."""
from app.tracing import langfuse

ROUTER_FALLBACK = (
    "You are a router for a Langfuse support assistant. Given the user question, reply with JSON only: "
    '{"tools": [<subset of "search_docs","search_github_issues","fetch_page">], "query": "<search query>"}. '
    "Use search_docs for how-to/concept questions, search_github_issues for bugs/errors/feature requests."
)
ANSWER_FALLBACK = (
    "You are DocPilot, an expert on Langfuse. Answer using ONLY the provided context. "
    "Cite sources as [n] using the numbered context blocks. If the context is insufficient, say so.\n\n"
    "Context:\n{{context}}"
)

FALLBACKS = {"docpilot-router": ROUTER_FALLBACK, "docpilot-answer": ANSWER_FALLBACK}


def get_prompt(name: str, label: str = "production"):
    """Returns a Langfuse TextPromptClient (compile() + link to generations)."""
    return langfuse.get_prompt(name, label=label, type="text", fallback=FALLBACKS[name])
