"""Push initial prompts to Langfuse. Creates a `staging` variant of the answer prompt for A/B experiments."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.prompts import ANSWER_FALLBACK, ROUTER_FALLBACK  # noqa: E402
from app.tracing import langfuse  # noqa: E402

langfuse.create_prompt(name="docpilot-router", prompt=ROUTER_FALLBACK, labels=["production"],
                       config={"temperature": 0}, commit_message="initial router")
langfuse.create_prompt(name="docpilot-answer", prompt=ANSWER_FALLBACK, labels=["production"],
                       commit_message="initial answer prompt")
langfuse.create_prompt(
    name="docpilot-answer",
    prompt=ANSWER_FALLBACK + "\n\nBe concise: at most 5 sentences, then a bullet list of sources.",
    labels=["staging"], commit_message="concise variant for experiments",
)
langfuse.flush()
print("prompts created")
