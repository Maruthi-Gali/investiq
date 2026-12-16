from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DocumentSearchRequest(BaseModel):
    """Request schema for searching uploaded documents."""

    query: str = Field(
        min_length=3,
        max_length=1000,
        description="Natural-language search query.",
    )

    limit: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of matching chunks.",
    )


class RetrievedDocumentChunk(BaseModel):
    """A document chunk retrieved from the vector database."""

    document_id: UUID
    chunk_id: int
    title: str
    document_type: str
    text: str
    page_numbers: list[int]
    similarity_score: float


class DocumentSearchResponse(BaseModel):
    """Response schema for document retrieval."""

    query: str
    total_results: int
    results: list[RetrievedDocumentChunk]