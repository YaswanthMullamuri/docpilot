"""Run the agent over golden-qa for each (prompt label x answer model) and compare runs in the UI."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from langfuse import Evaluation  # noqa: E402

from app.agent import run_agent  # noqa: E402
from app.tracing import langfuse  # noqa: E402

VARIANTS = [("production", "claude-haiku-5-5"), ("staging", "claude-haiku-5-5"), ("production", "gpt-4o-mini")]


def has_sources(*, output, **_):
    return Evaluation(name="has_sources", value=1.0 if output["sources"] else 0.0)


def non_empty(*, output, **_):
    return Evaluation(name="answer_length", value=len(output["answer"]))


for label, model in VARIANTS:
    ds = langfuse.get_dataset("golden-qa")

    def task(*, item, **_):
        return run_agent(item.input["question"], answer_model=model, prompt_label=label)

    res = ds.run_experiment(name="prompt-x-model", run_name=f"{label}/{model}", task=task,
                            evaluators=[has_sources, non_empty])
    print(res.format())
langfuse.flush()
