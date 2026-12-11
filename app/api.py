import uuid

from fastapi import FastAPI
from pydantic import BaseModel

from app.agent import run_agent
from app.tracing import langfuse

app = FastAPI(title="DocPilot")


class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None
    user_id: str | None = None
    answer_model: str | None = None
    prompt_label: str = "production"


class FeedbackRequest(BaseModel):
    trace_id: str
    value: int  # 1 = thumbs up, 0 = thumbs down
    comment: str | None = None


@app.get("/health")
def health():
    return {"ok": True, "langfuse_auth": langfuse.auth_check()}


@app.post("/chat")
def chat(req: ChatRequest):
    return run_agent(
        req.question,
        session_id=req.session_id or str(uuid.uuid4()),
        user_id=req.user_id,
        answer_model=req.answer_model,
        prompt_label=req.prompt_label,
    )


@app.post("/feedback")
def feedback(req: FeedbackRequest):
    langfuse.create_score(
        trace_id=req.trace_id, name="user-feedback", value=req.value, data_type="BOOLEAN", comment=req.comment
    )
    return {"ok": True}
