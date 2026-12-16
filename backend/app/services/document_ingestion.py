import logging
import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.integrations.embeddings.base import EmbeddingProvider
from backend.app.integrations.vector_store.base import VectorStore
from backend.app.models import Company, Document
from backend.app.schemas.document import DocumentCreate
from backend.app.services.document_chunking import chunk_document_pages
from backend.app.services.document_storage import (
    calculate_file_hash,
    delete_document,
    save_document,
    validate_pdf_content,
    validate_pdf_file,
)
from backend.app.services.pdf_extraction import extract_pdf_text

logger = logging.getLogger(__name__)


class DocumentIngestionError(Exception):
    """Raised when document ingestion fails."""


class DuplicateDocumentError(DocumentIngestionError):
    """Raised when a document already exists."""


def _mark_document_failed(
    db: Session,
    document: Document,
) -> None:
    try:
        db.rollback()

        document.processing_status = "FAILED"
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Failed to update document processing status: %s",
            document.id,
        )


async def ingest_document(
    db: Session,
    company_id: uuid.UUID,
    title: str,
    document_type: str,
    file: UploadFile,
    embedding_provider: EmbeddingProvider,
    vector_store: VectorStore,
    data_source_id: uuid.UUID | None = None,
    reporting_period: str | None = None,
    reporting_date=None,
    source_url: str | None = None,
) -> Document:

    # 1. Verify that the company exists.
    company = db.get(Company, company_id)

    if company is None:
        raise ValueError("Company not found.")

    # 2. Validate uploaded file.
    validate_pdf_file(file)

    file_hash, content = await calculate_file_hash(file)

    validate_pdf_content(content)

    # 3. Check for duplicate documents.
    existing_document = (
        db.query(Document)
        .filter(
            Document.company_id == company_id,
            Document.file_hash == file_hash,
        )
        .first()
    )

    if existing_document is not None:
        raise DuplicateDocumentError(
            "This document has already been uploaded for this company."
        )

    # 4. Save PDF locally.
    storage_path = save_document(
        content=content,
        file_hash=file_hash,
        original_filename=file.filename or "document.pdf",
    )

    # 5. Validate document metadata.
    try:
        document_data = DocumentCreate(
            company_id=company_id,
            data_source_id=data_source_id,
            title=title,
            document_type=document_type,
            reporting_period=reporting_period,
            reporting_date=reporting_date,
            source_url=source_url,
            storage_path=storage_path,
            file_name=Path(file.filename or "document.pdf").name,
            file_type="application/pdf",
            file_hash=file_hash,
        )

    except Exception:
        delete_document(storage_path)
        raise

    # 6. Create PostgreSQL document record.
    document = Document(
        **document_data.model_dump()
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)

    except IntegrityError as exc:
        db.rollback()
        delete_document(storage_path)

        raise DuplicateDocumentError(
            "This document already exists."
        ) from exc

    except SQLAlchemyError:
        db.rollback()
        delete_document(storage_path)

        logger.exception(
            "Failed to create document record."
        )
        raise

    # 7. Initialize vector store configuration.
    settings = get_settings()
    collection_name = settings.QDRANT_COLLECTION_NAME

    # 8. Start document processing.
    try:
        document.processing_status = "PROCESSING"
        db.commit()

        # 8. Extract PDF text.
        absolute_path = (
            Path(__file__).resolve().parents[3]
            / document.storage_path
        )

        extracted_pages = extract_pdf_text(absolute_path)

        # 9. Split extracted text into chunks.
        chunks = chunk_document_pages(extracted_pages)

        if not chunks:
            raise DocumentIngestionError(
                "No text chunks were generated."
            )

        # 10. Generate embeddings.
        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        embeddings = embedding_provider.embed_texts(texts)

        if len(embeddings) != len(chunks):
            raise DocumentIngestionError(
                "Embedding count does not match chunk count."
            )

        # 11. Verify embedding dimensions.
        if any(
            len(vector) != embedding_provider.dimensions
            for vector in embeddings
        ):
            raise DocumentIngestionError(
                "Embedding dimensions do not match provider configuration."
            )

        # 12. Initialize Qdrant collection.

        vector_store.create_collection(
            collection_name=collection_name,
            vector_size=embedding_provider.dimensions,
        )

        # 13. Prepare Qdrant points.
        points = []

        for chunk, embedding in zip(chunks, embeddings):
            points.append(
                {
                    "id": str(uuid.uuid4()),
                    "vector": embedding,
                    "payload": {
                        "document_id": str(document.id),
                        "company_id": str(company_id),
                        "chunk_id": chunk["chunk_id"],
                        "page_numbers": chunk["page_numbers"],
                        "text": chunk["text"],
                        "title": document.title,
                        "document_type": document.document_type,
                    },
                }
            )

        # 14. Store vectors in Qdrant.
        vector_store.upsert_vectors(
            collection_name=collection_name,
            points=points,
        )

        # 15. Mark document as completed.
        document.processing_status = "COMPLETED"
        document.total_chunks = len(chunks)
        document.embedding_model = embedding_provider.model_name

        db.commit()
        db.refresh(document)

        logger.info(
            "Document ingestion completed: "
            "document_id=%s, chunks=%s, embedding_model=%s",
            document.id,
            document.total_chunks,
            document.embedding_model,
        )

        return document

    except Exception as exc:

        # Remove any partially stored vectors.
        try:
            if vector_store.collection_exists(collection_name):
                vector_store.delete_vectors(
                    collection_name=collection_name,
                    document_id=str(document.id),
                )

        except Exception:
            logger.exception(
                "Failed to clean up Qdrant vectors: %s",
                document.id,
            )

        _mark_document_failed(db, document)

        logger.exception(
            "Document ingestion failed: document_id=%s",
            document.id,
        )

        raise DocumentIngestionError(
            "Document processing failed."
        ) from exc