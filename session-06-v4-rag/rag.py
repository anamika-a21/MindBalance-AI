
from pathlib import Path
import hashlib

import chromadb
from pypdf import PdfReader

from ai_service import embed_text, generate_text

DB_PATH = Path(__file__).parent / "chroma_db"


def extract_pdf_text(file_obj) -> str:
    reader = PdfReader(file_obj)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(f"[Page {number}]\n{text}")
    return "\n\n".join(pages)


def chunk_text(text: str, size: int = 1200, overlap: int = 180) -> list[str]:
    cleaned = " ".join(text.split())
    chunks = []
    start = 0
    while start < len(cleaned):
        end = min(start + size, len(cleaned))
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = end - overlap
    return chunks


def _collection():
    client = chromadb.PersistentClient(path=str(DB_PATH))
    return client.get_or_create_collection(
        "mindbalance_documents",
        metadata={"hnsw:space": "cosine"},
    )


def index_document(name: str, text: str) -> int:
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("No readable text found.")

    doc_hash = hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]
    ids, embeddings, metadata = [], [], []

    for i, chunk in enumerate(chunks):
        ids.append(f"{doc_hash}-{i}")
        embeddings.append(embed_text(chunk))
        metadata.append({"document": name, "chunk": i + 1})

    collection = _collection()
    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadata,
    )
    return len(chunks)


def ask_document(question: str, top_k: int = 4):
    collection = _collection()
    if collection.count() == 0:
        raise RuntimeError("No document indexed yet.")

    result = collection.query(
        query_embeddings=[embed_text(question)],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    docs = result["documents"][0]
    metas = result["metadatas"][0]
    distances = result["distances"][0]

    sources = []
    context = []
    for idx, (doc, meta, distance) in enumerate(zip(docs, metas, distances), start=1):
        context.append(f"Source {idx}: {doc}")
        sources.append({
            "source": idx,
            "document": meta.get("document", "Unknown"),
            "chunk": meta.get("chunk", "?"),
            "distance": round(float(distance), 4),
            "text": doc,
        })

    prompt = f"""
Answer using only the document context.

Question:
{question}

Context:
{chr(10).join(context)}

Rules:
- Do not invent information.
- If the answer is missing, say so.
- Refer to Source 1, Source 2, and so on.
"""
    answer, _ = generate_text(prompt)
    return answer, sources
