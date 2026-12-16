from app.embeddings.embedding_model import generate_embeddings
from app.generation.llm import generate_answer
from app.ingestion.document_loader import load_document
from app.ingestion.text_splitter import split_text
from app.retrieval.retriever import retrieve_documents
from app.schemas.chat import ChatResponse, SourceChunk
from app.vectorstore.chroma_db import add_documents


def ingest_document(
    file_path: str,
    document_id: str,
    filename: str,
) -> dict:
    """Load, split, embed, and store a document in ChromaDB."""
    document = load_document(file_path)
    chunks = split_text(document["text"])

    if not chunks:
        raise ValueError("Document produced no text chunks.")

    embeddings = generate_embeddings(chunks)
    ids = [f"{document_id}_{idx}" for idx in range(len(chunks))]
    metadatas = [
        {
            "document_id": document_id,
            "filename": filename,
            "file_type": document["file_type"],
            "chunk_index": idx,
        }
        for idx in range(len(chunks))
    ]

    add_documents(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return {
        "file_type": document["file_type"],
        "character_count": document["character_count"],
        "chunk_count": len(chunks),
    }


def answer_question(
    question: str,
    top_k: int | None = None,
) -> ChatResponse:
    """Retrieve relevant chunks and generate a grounded answer."""
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Question cannot be empty.")

    retrieved = retrieve_documents(cleaned_question, top_k=top_k)

    if not retrieved:
        return ChatResponse(
            answer="No relevant information was found in the uploaded documents.",
            sources=[],
        )

    context_parts = []
    sources: list[SourceChunk] = []

    for item in retrieved:
        metadata = item.get("metadata") or {}
        filename = metadata.get("filename", "Unknown")
        chunk_index = int(metadata.get("chunk_index", 0))
        content = item.get("content", "")

        context_parts.append(
            f"[Source: {filename} | Chunk {chunk_index + 1}]\n{content}"
        )
        sources.append(
            SourceChunk(
                document_id=str(metadata.get("document_id", "")),
                filename=str(filename),
                chunk_index=chunk_index,
                content=content,
                distance=item.get("distance"),
            )
        )

    context = "\n\n---\n\n".join(context_parts)
    answer = generate_answer(cleaned_question, context)

    return ChatResponse(answer=answer, sources=sources)
