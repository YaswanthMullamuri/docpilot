"""Provider-agnostic LLM calls. OpenAI traced via langfuse.openai, Anthropic via OpenTelemetry."""
import anthropic
from langfuse import propagate_attributes
from langfuse.openai import OpenAI

from app.config import settings
from app.tracing import langfuse  # noqa: F401  (ensures client + instrumentation are initialised)

_clients: dict = {}


def openai_client() -> OpenAI:
    if "openai" not in _clients:
        _clients["openai"] = OpenAI(api_key=settings.openai_api_key or None)
    return _clients["openai"]


def anthropic_client() -> anthropic.Anthropic:
    if "anthropic" not in _clients:
        _clients["anthropic"] = anthropic.Anthropic(api_key=settings.anthropic_api_key or None)
    return _clients["anthropic"]


def chat(model: str, system: str, user: str, *, prompt=None, name: str = "llm-call", max_tokens: int = 1024) -> str:
    """Single-turn call. `prompt` is a Langfuse prompt client to link to the generation."""
    if model.startswith("claude"):
        # Anthropic goes through OTel instrumentation; link the prompt through propagated attributes.
        with propagate_attributes(prompt=prompt) if prompt is not None else _nullcontext():
            resp = anthropic_client().messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
        return "".join(b.text for b in resp.content if b.type == "text")

    resp = openai_client().chat.completions.create(
        model=model,
        name=name,
        langfuse_prompt=prompt,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        max_tokens=max_tokens,
    )
    return resp.choices[0].message.content or ""


class _nullcontext:
    def __enter__(self):
        return None

    def __exit__(self, *a):
        return False
