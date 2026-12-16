from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User question to answer")
    top_k: int | None = Field(
        default=None,
        ge=1,
        le=20,
        description="Number of relevant chunks to retrieve",
    )


class SourceChunk(BaseModel):
    document_id: str = ""
    filename: str = "Unknown"
    chunk_index: int = 0
    content: str
    distance: float | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk] = []
