"""Langfuse client setup: environment, release, PII masking, Anthropic OTel instrumentation."""
import os
import re
from typing import Any

from langfuse import Langfuse

from app.config import settings

# Langfuse reads these from the environment; export before the client is created.
os.environ.setdefault("LANGFUSE_PUBLIC_KEY", settings.langfuse_public_key)
os.environ.setdefault("LANGFUSE_SECRET_KEY", settings.langfuse_secret_key)
os.environ.setdefault("LANGFUSE_BASE_URL", settings.langfuse_base_url)

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_SECRET = re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|sk-ant-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|pk-lf-[\w-]+|sk-lf-[\w-]+)\b")


def mask(data: Any, **kwargs: Any) -> Any:
    """Redact emails and API keys from anything sent to Langfuse (recursive)."""
    if isinstance(data, str):
        return _SECRET.sub("[REDACTED_SECRET]", _EMAIL.sub("[REDACTED_EMAIL]", data))
    if isinstance(data, dict):
        return {k: mask(v) for k, v in data.items()}
    if isinstance(data, (list, tuple)):
        return type(data)(mask(v) for v in data)
    return data


def init_langfuse() -> Langfuse:
    client = Langfuse(
        environment=settings.app_env,
        release=os.getenv("APP_RELEASE", "docpilot-0.1.0"),
        mask=mask,
    )
    try:
        from opentelemetry.instrumentation.anthropic import AnthropicInstrumentor

        AnthropicInstrumentor().instrument()
    except Exception as exc:  # keep the app usable even if instrumentation breaks
        print(f"[tracing] Anthropic instrumentation unavailable: {exc}")
    return client


langfuse = init_langfuse()
