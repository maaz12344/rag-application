from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    message: str
    document_id: str
    filename: str
    file_type: str
    character_count: int
    chunk_count: int


class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    file_type: str
    chunk_count: int


class DocumentListResponse(BaseModel):
    documents: list[DocumentInfo]


class DocumentDeleteResponse(BaseModel):
    message: str
    document_id: str
    deleted_chunks: int
