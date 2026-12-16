from datetime import date, datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


ALLOWED_DOCUMENT_TYPES = {
    "ANNUAL_REPORT",
    "QUARTERLY_REPORT",
    "SEC_10K",
    "SEC_10Q",
    "SEC_8K",
    "EARNINGS_TRANSCRIPT",
    "INVESTOR_PRESENTATION",
    "CORPORATE_ANNOUNCEMENT",
}

ALLOWED_PROCESSING_STATUSES = {
    "PENDING",
    "PROCESSING",
    "COMPLETED",
    "FAILED",
}


class DocumentCreate(BaseModel):
    company_id: UUID

    data_source_id: UUID | None = None

    title: str = Field(
        min_length=1,
        max_length=500,
    )

    document_type: str

    reporting_period: str | None = Field(
        default=None,
        max_length=30,
    )

    reporting_date: date | None = None

    source_url: str | None = Field(
        default=None,
        max_length=1000,
    )

    storage_path: str | None = Field(
        default=None,
        max_length=1000,
    )

    file_name: str = Field(
        min_length=1,
        max_length=255,
    )

    file_type: str = Field(
        min_length=1,
        max_length=50,
    )

    file_hash: str = Field(
        min_length=64,
        max_length=64,
    )

    @field_validator("title", "file_name", "file_type")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("document_type")
    @classmethod
    def validate_document_type(cls, value: str) -> str:
        value = value.strip().upper()

        if value not in ALLOWED_DOCUMENT_TYPES:
            raise ValueError(
                f"document_type must be one of "
                f"{sorted(ALLOWED_DOCUMENT_TYPES)}."
            )

        return value

    @field_validator("file_hash")
    @classmethod
    def validate_file_hash(cls, value: str) -> str:
        value = value.strip().lower()

        if len(value) != 64:
            raise ValueError(
                "file_hash must be a 64-character SHA-256 hash."
            )

        if any(char not in "0123456789abcdef" for char in value):
            raise ValueError(
                "file_hash must contain only hexadecimal characters."
            )

        return value


class DocumentUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )

    document_type: str | None = None

    reporting_period: str | None = Field(
        default=None,
        max_length=30,
    )

    reporting_date: date | None = None

    source_url: str | None = Field(
        default=None,
        max_length=1000,
    )

    processing_status: str | None = None

    total_chunks: int | None = Field(
        default=None,
        ge=0,
    )

    embedding_model: str | None = Field(
        default=None,
        max_length=150,
    )

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str | None) -> str | None:
        if value is None:
            return None

        return value.strip()

    @field_validator("document_type")
    @classmethod
    def validate_document_type(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip().upper()

        if value not in ALLOWED_DOCUMENT_TYPES:
            raise ValueError(
                f"document_type must be one of "
                f"{sorted(ALLOWED_DOCUMENT_TYPES)}."
            )

        return value

    @field_validator("processing_status")
    @classmethod
    def validate_processing_status(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip().upper()

        if value not in ALLOWED_PROCESSING_STATUSES:
            raise ValueError(
                f"processing_status must be one of "
                f"{sorted(ALLOWED_PROCESSING_STATUSES)}."
            )

        return value


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    data_source_id: UUID | None

    title: str
    document_type: str

    reporting_period: str | None
    reporting_date: date | None

    source_url: str | None
    storage_path: str | None

    file_name: str
    file_type: str
    file_hash: str

    processing_status: str
    total_chunks: int
    embedding_model: str | None

    created_at: datetime
    updated_at: datetime


class DocumentProcessingResponse(BaseModel):
    document_id: UUID

    processing_status: str

    total_chunks: int

    message: str