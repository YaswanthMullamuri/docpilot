"""Clone langfuse-docs, chunk .mdx pages, embed with OpenAI, store in Chroma."""
import subprocess
import sys
from pathlib import Path

import chromadb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings  # noqa: E402
from app.llm import openai_client  # noqa: E402

DATA = Path("data/langfuse-docs")
CHUNK, OVERLAP = 1500, 200
SECTIONS = ["docs", "self-hosting", "faq", "integrations"]  # skip blog/changelog/marketing noise


def chunks(text: str):
    step = CHUNK - OVERLAP
    for i in range(0, max(len(text), 1), step):
        yield text[i : i + CHUNK]


def main():
    if not DATA.exists():
        DATA.parent.mkdir(exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", "https://github.com/langfuse/langfuse-docs", str(DATA)], check=True)
    col = chromadb.PersistentClient(path=settings.chroma_path).get_or_create_collection("langfuse_docs")
    batch_ids, batch_docs, batch_meta = [], [], []
    content = DATA / "content"
    files = [f for sec in SECTIONS for f in sorted((content / sec).rglob("*.md*"))]
    print(f"found {len(files)} pages")
    for f in files:
        rel = f.relative_to(content).with_suffix("")
        if rel.name == "index":
            rel = rel.parent
        url = f"https://langfuse.com/{rel}"
        for n, c in enumerate(chunks(f.read_text(errors="ignore"))):
            batch_ids.append(f"{f.relative_to(content)}#{n}")
            batch_docs.append(c)
            batch_meta.append({"source": url})
            if len(batch_ids) >= 64:
                flush(col, batch_ids, batch_docs, batch_meta)
                batch_ids, batch_docs, batch_meta = [], [], []
    if batch_ids:
        flush(col, batch_ids, batch_docs, batch_meta)
    print("indexed", col.count(), "chunks")


def flush(col, ids, docs, metas):
    emb = [d.embedding for d in openai_client().embeddings.create(model="text-embedding-3-small", input=docs).data]
    col.upsert(ids=ids, documents=docs, metadatas=metas, embeddings=emb)


if __name__ == "__main__":
    main()
