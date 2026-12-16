
import chromadb

from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def get_chroma_client():
    return chromadb.PersistentClient(
        path=settings.CHROMA_PERSIST_DIRECTORY
    )


@lru_cache(maxsize=1)
def get_collection():
    client = get_chroma_client()

    return client.get_or_create_collection(
        name="rag_documents",
        metadata={"hnsw:space": "cosine"},
    )


def add_documents(
    ids: list[str],
    documents: list[str],
    embeddings: list[list[float]],
    metadatas: list[dict],
):
    collection = get_collection()

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def search_documents(
    query_embedding: list[float],
    top_k: int | None = None,
):
    collection = get_collection()

    if collection.count() == 0:
        return {
            "documents": [],
            "metadatas": [],
            "distances": [],
        }

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(
            top_k or settings.TOP_K,
            collection.count(),
        ),
        include=["documents", "metadatas", "distances"],
    )

    return {
        "documents": results["documents"][0],
        "metadatas": results["metadatas"][0],
        "distances": results["distances"][0],
    }


def list_documents() -> list[dict]:
    """Return unique indexed documents with their chunk counts."""
    collection = get_collection()

    if collection.count() == 0:
        return []

    results = collection.get(include=["metadatas"])
    docs_by_id: dict[str, dict] = {}

    for metadata in results.get("metadatas") or []:
        if not metadata:
            continue
        doc_id = metadata.get("document_id")
        if not doc_id:
            continue
        if doc_id not in docs_by_id:
            docs_by_id[doc_id] = {
                "document_id": doc_id,
                "filename": metadata.get("filename", "Unknown"),
                "file_type": metadata.get("file_type", ""),
                "chunk_count": 0,
            }
        docs_by_id[doc_id]["chunk_count"] += 1

    return list(docs_by_id.values())


def delete_document(document_id: str) -> int:
    """Delete all chunks belonging to a document_id and return deleted count."""
    collection = get_collection()

    if collection.count() == 0:
        return 0

    existing = collection.get(where={"document_id": document_id})
    ids = existing.get("ids") or []
    if not ids:
        return 0

    collection.delete(ids=ids)
    return len(ids)
