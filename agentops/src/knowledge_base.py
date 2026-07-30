"""RAG knowledge base: ingests markdown docs into ChromaDB and retrieves
relevant passages for a given query."""
from __future__ import annotations

import glob
import os
import uuid

import chromadb
from chromadb.utils import embedding_functions

from src.config import settings

_COLLECTION_NAME = "support_kb"


def _get_client() -> chromadb.ClientAPI:
    return chromadb.PersistentClient(path=settings.vector_db_dir)


def _get_embedding_fn():
    # Local sentence-transformers model — no external API call needed.
    return embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )


def _chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return [c.strip() for c in chunks if c.strip()]


def ingest_knowledge_base() -> int:
    """Reads all markdown files in the knowledge base dir and writes them
    into the Chroma collection. Returns the number of chunks ingested."""
    client = _get_client()
    collection = client.get_or_create_collection(
        name=_COLLECTION_NAME, embedding_function=_get_embedding_fn()
    )

    doc_paths = glob.glob(os.path.join(settings.knowledge_base_dir, "*.md"))
    total_chunks = 0

    for path in doc_paths:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        chunks = _chunk_text(text)
        if not chunks:
            continue
        ids = [str(uuid.uuid4()) for _ in chunks]
        metadatas = [{"source": os.path.basename(path)} for _ in chunks]
        collection.add(documents=chunks, ids=ids, metadatas=metadatas)
        total_chunks += len(chunks)

    return total_chunks


def search_knowledge_base(query: str, top_k: int = 3) -> list[dict]:
    """Returns the top_k most relevant chunks for a query, each with its
    source document and text."""
    client = _get_client()
    collection = client.get_or_create_collection(
        name=_COLLECTION_NAME, embedding_function=_get_embedding_fn()
    )
    if collection.count() == 0:
        return []

    results = collection.query(query_texts=[query], n_results=min(top_k, collection.count()))
    hits = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        hits.append({"text": doc, "source": meta.get("source", "unknown")})
    return hits
