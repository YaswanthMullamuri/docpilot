"""Create the golden-qa dataset. Extend GOLDEN to ~30 pairs; verify answers against the docs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.tracing import langfuse  # noqa: E402

GOLDEN = [
    ("How do I add a user id and session id to a trace in the Python SDK?", "Use propagate_attributes(user_id=..., session_id=...) around the traced code."),
    ("How do I link a prompt version to a generation?", "Fetch the prompt with get_prompt and pass it to the generation (langfuse_prompt for the OpenAI wrapper)."),
    ("How can I self-host Langfuse locally?", "Use the docker compose setup from the langfuse repository."),
]

langfuse.create_dataset(name="golden-qa", description="Hand-verified Langfuse questions")
for q, a in GOLDEN:
    langfuse.create_dataset_item(dataset_name="golden-qa", input={"question": q}, expected_output={"answer": a})
langfuse.flush()
print(f"seeded {len(GOLDEN)} items")
