from __future__ import annotations

import hashlib
from pathlib import Path

import chromadb
from pypdf import PdfReader

from ai_service import embed_text, generate_text

DB_PATH = Path(__file__).parent / "chroma_db"
COLLECTION_NAME = "mindbalance_documents"


def extract_pdf_text(file_obj) -> str:
    reader = PdfReader(file_obj)
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(f"[Page {page_number}]\n{text}")
    return "\n\n".join(pages)


def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 180) -> list[str]:
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    chunks = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = max(0, end - overlap)
    return chunks


def _collection():
    client = chromadb.PersistentClient(path=str(DB_PATH))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def index_document(document_name: str, text: str) -> int:
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("No readable text was found in this document.")

    collection = _collection()
    doc_hash = hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]
    ids, embeddings, metadata = [], [], []

    for index, chunk in enumerate(chunks):
        ids.append(f"{doc_hash}-{index}")
        embeddings.append(embed_text(chunk))
        metadata.append({
            "document": document_name,
            "chunk": index + 1,
        })

    try:
        collection.delete(where={"document": document_name})
    except Exception:
        pass

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadata,
    )
    return len(chunks)


def ask_document(question: str, top_k: int = 4) -> tuple[str, list[dict]]:
    collection = _collection()
    if collection.count() == 0:
        raise RuntimeError("No document has been indexed yet.")

    query_embedding = embed_text(question)
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    sources = []
    context_parts = []
    for position, (doc, meta, distance) in enumerate(
        zip(documents, metadatas, distances), start=1
    ):
        context_parts.append(f"Source {position}: {doc}")
        sources.append({
            "source": position,
            "document": meta.get("document", "Unknown"),
            "chunk": meta.get("chunk", "?"),
            "distance": round(float(distance), 4),
            "text": doc,
        })

    prompt = f"""
Answer the student's question using only the document context below.

Question:
{question}

Document context:
{chr(10).join(context_parts)}

Rules:
- Do not invent information.
- If the answer is not present, clearly say that it was not found.
- Keep the answer concise and student-friendly.
- Refer to sources as Source 1, Source 2, and so on.
"""
    answer = generate_text(prompt).text
    return answer, sources
