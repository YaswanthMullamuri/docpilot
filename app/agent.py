"""router -> tools -> answer. The whole run is one `agent` observation with nested children."""
import json
import re

from langfuse import observe, propagate_attributes

from app.config import settings
from app.llm import chat
from app.prompts import get_prompt
from app.tools import TOOLS
from app.tracing import langfuse


def _parse_route(raw: str, question: str) -> dict:
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        route = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        route = {}
    tools = [t for t in route.get("tools", []) if t in TOOLS] or ["search_docs"]
    return {"tools": tools, "query": route.get("query") or question}


@observe(as_type="chain", name="route")
def route(question: str) -> dict:
    prompt = get_prompt("docpilot-router")
    raw = chat(settings.router_model, prompt.compile(), question, prompt=prompt, name="router", max_tokens=200)
    return _parse_route(raw, question)


@observe(as_type="agent", name="docpilot-agent")
def run_agent(
    question: str,
    *,
    session_id: str | None = None,
    user_id: str | None = None,
    answer_model: str | None = None,
    prompt_label: str = "production",
) -> dict:
    model = answer_model or settings.answer_model
    with propagate_attributes(
        session_id=session_id,
        user_id=user_id,
        tags=["docpilot", f"model:{model}"],
        metadata={"prompt_label": prompt_label},
        version="0.1.0",
    ):
        plan = route(question)
        sources: list[dict] = []
        for tool in plan["tools"]:
            arg = plan["query"]
            try:
                sources += TOOLS[tool](arg)
            except Exception as exc:  # a failing tool must not kill the run; it shows as an error span
                langfuse.update_current_span(level="WARNING", status_message=f"{tool} failed: {exc}")

        context = "\n\n".join(f"[{i + 1}] ({s['source']})\n{s['text']}" for i, s in enumerate(sources))
        prompt = get_prompt("docpilot-answer", label=prompt_label)
        answer = chat(model, prompt.compile(context=context or "(no results)"), question, prompt=prompt, name="answer")
        return {
            "answer": answer,
            "sources": [s["source"] for s in sources],
            "trace_id": langfuse.get_current_trace_id(),
        }
