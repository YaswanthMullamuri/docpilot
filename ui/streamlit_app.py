import uuid

import httpx
import streamlit as st

API = "http://localhost:8000"
st.title("DocPilot: ask about Langfuse")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.history = []

model = st.sidebar.selectbox("Answer model", ["claude-haiku-5-5", "gpt-4o-mini"])
label = st.sidebar.selectbox("Prompt label", ["production", "staging"])
user_id = st.sidebar.text_input("User id", "demo-user")

for i, m in enumerate(st.session_state.history):
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant":
            up, down, _ = st.columns([1, 1, 8])
            for col, val, icon in ((up, 1, "👍"), (down, 0, "👎")):
                if col.button(icon, key=f"fb{i}{val}"):
                    httpx.post(f"{API}/feedback", json={"trace_id": m["trace_id"], "value": val})
                    st.toast("Thanks for the feedback")

if q := st.chat_input("Ask a question"):
    st.session_state.history.append({"role": "user", "content": q})
    r = httpx.post(
        f"{API}/chat",
        json={"question": q, "session_id": st.session_state.session_id, "user_id": user_id,
              "answer_model": model, "prompt_label": label},
        timeout=120,
    ).json()
    srcs = "\n".join(f"- {s}" for s in dict.fromkeys(r["sources"]))
    st.session_state.history.append(
        {"role": "assistant", "content": f"{r['answer']}\n\n**Sources**\n{srcs}", "trace_id": r["trace_id"]}
    )
    st.rerun()
