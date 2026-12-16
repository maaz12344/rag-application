from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import settings
from app.ingestion.document_loader import SUPPORTED_EXTENSIONS
from app.schemas.document import (
    DocumentDeleteResponse,
    DocumentInfo,
    DocumentListResponse,
    DocumentUploadResponse,
)
from app.services.rag_service import ingest_document
from app.vectorstore.chroma_db import delete_document, list_documents

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.get("", response_model=DocumentListResponse)
async def get_documents():
    docs = [DocumentInfo(**doc) for doc in list_documents()]
    return DocumentListResponse(documents=docs)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported.",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(status_code=400, detail="Empty file.")

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 10 MB limit.",
        )

    upload_dir = Path(settings.UPLOAD_DIRECTORY)
    upload_dir.mkdir(parents=True, exist_ok=True)

    document_id = str(uuid4())
    safe_filename = f"{document_id}{extension}"
    file_path = upload_dir / safe_filename

    try:
        file_path.write_bytes(content)

        result = ingest_document(
            file_path=str(file_path),
            document_id=document_id,
            filename=filename,
        )

        return DocumentUploadResponse(
            message="Document processed and indexed successfully",
            document_id=document_id,
            filename=filename,
            file_type=result["file_type"],
            character_count=result["character_count"],
            chunk_count=result["chunk_count"],
        )

    except Exception as exc:
        file_path.unlink(missing_ok=True)

        if isinstance(exc, ValueError):
            raise HTTPException(status_code=422, detail=str(exc))

        raise HTTPException(
            status_code=500,
            detail="Document processing failed.",
        ) from exc
    finally:
        await file.close()


@router.delete("/{document_id}", response_model=DocumentDeleteResponse)
async def remove_document(document_id: str):
    deleted_chunks = delete_document(document_id)

    upload_dir = Path(settings.UPLOAD_DIRECTORY)
    removed_file = False
    if upload_dir.exists():
        for path in upload_dir.glob(f"{document_id}.*"):
            path.unlink(missing_ok=True)
            removed_file = True

    if deleted_chunks == 0 and not removed_file:
        raise HTTPException(status_code=404, detail="Document not found.")

    return DocumentDeleteResponse(
        message="Document deleted successfully",
        document_id=document_id,
        deleted_chunks=deleted_chunks,
    )
