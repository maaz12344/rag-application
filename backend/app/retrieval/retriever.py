
from app.core.config import settings
from app.embeddings.embedding_model import generate_embedding
from app.vectorstore.chroma_db import search_documents


def retrieve_documents(
    query: str,
    top_k: int | None = None,
) -> list[dict]:

    if not query.strip():
        return []

    query_embedding = generate_embedding(query)

    results = search_documents(
        query_embedding=query_embedding,
        top_k=top_k or settings.TOP_K,
    )

    retrieved = []

    for document, metadata, distance in zip(
        results["documents"],
        results["metadatas"],
        results["distances"],
    ):
        retrieved.append({
            "content": document,
            "metadata": metadata,
            "distance": distance,
        })

    return retrieved
