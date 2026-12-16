from io import BytesIO

import pymupdf
import pytest
from fastapi import UploadFile

from backend.app.integrations.embeddings.mock import MockEmbeddingProvider
from backend.app.integrations.vector_store.qdrant_store import QdrantVectorStore
from backend.app.models import Company
from backend.app.services.document_ingestion import ingest_document
from backend.app.services import document_ingestion


def create_test_pdf():
    """Generate a PDF containing sample financial information."""

    pdf = pymupdf.open()

    page = pdf.new_page()

    page.insert_text(
        (72, 72),
        "Annual Revenue: 5000000 USD. Net Profit: 1200000 USD.",
    )

    content = pdf.tobytes()
    pdf.close()

    return content


@pytest.fixture
def ingestion_dependencies(tmp_path):
    """Create temporary embedding and vector-store dependencies."""

    embedding_provider = MockEmbeddingProvider(dimensions=384)

    vector_store = QdrantVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    yield embedding_provider, vector_store

    vector_store.close()




@pytest.fixture
def anyio_backend():
    return "asyncio"

@pytest.mark.anyio
async def test_successful_document_ingestion(
    db_session,
    ingestion_dependencies,
):
    embedding_provider, vector_store = ingestion_dependencies

    # Create test company.
    company = Company(
        name="Test Company",
        country_code="US",
        sector="Technology",
        industry="Software",
    )

    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)

    # Generate PDF.
    pdf_content = create_test_pdf()

    upload = UploadFile(
        filename="annual_report.pdf",
        file=BytesIO(pdf_content),
        headers={
            "content-type": "application/pdf",
        },
    )

    # Execute ingestion.
    document = await ingest_document(
        db=db_session,
        company_id=company.id,
        title="Test Annual Report",
        document_type="ANNUAL_REPORT",
        file=upload,
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    # Verify PostgreSQL document record.
    assert document.company_id == company.id
    assert document.title == "Test Annual Report"
    assert document.document_type == "ANNUAL_REPORT"

    # Verify processing status.
    assert document.processing_status == "COMPLETED"

    # Verify chunk information.
    assert document.total_chunks > 0

    # Verify embedding provider.
    assert document.embedding_model == "mock-embedding-model"

    # Verify Qdrant collection.
    assert vector_store.collection_exists("investiq_documents")

    # Verify vectors were stored.
    query_vector = embedding_provider.embed_query(
        "Annual Revenue: 5000000 USD. Net Profit: 1200000 USD."
    )

    results = vector_store.search_vectors(
        collection_name="investiq_documents",
        query_vector=query_vector,
        limit=5,
    )

    assert len(results) > 0

    # Verify document metadata in Qdrant.
    assert results[0]["payload"]["document_id"] == str(document.id)

@pytest.mark.anyio
async def test_duplicate_document_rejected(
    db_session,
    ingestion_dependencies,
):
    from backend.app.services.document_ingestion import (
        DuplicateDocumentError,
    )

    embedding_provider, vector_store = ingestion_dependencies

    company = Company(
        name="Duplicate Test Company",
        country_code="US",
        sector="Technology",
    )

    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)

    pdf_content = create_test_pdf()

    # First upload.
    first_upload = UploadFile(
        filename="annual_report.pdf",
        file=BytesIO(pdf_content),
        headers={"content-type": "application/pdf"},
    )

    first_document = await ingest_document(
        db=db_session,
        company_id=company.id,
        title="Annual Report",
        document_type="ANNUAL_REPORT",
        file=first_upload,
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    assert first_document.processing_status == "COMPLETED"

    # Second upload with identical content.
    second_upload = UploadFile(
        filename="annual_report_copy.pdf",
        file=BytesIO(pdf_content),
        headers={"content-type": "application/pdf"},
    )

    with pytest.raises(DuplicateDocumentError):
        await ingest_document(
            db=db_session,
            company_id=company.id,
            title="Annual Report Copy",
            document_type="ANNUAL_REPORT",
            file=second_upload,
            embedding_provider=embedding_provider,
            vector_store=vector_store,
        )


@pytest.mark.anyio
async def test_ingestion_rejects_unknown_company(
    db_session,
    ingestion_dependencies,
):
    embedding_provider, vector_store = ingestion_dependencies

    upload = UploadFile(
        filename="annual_report.pdf",
        file=BytesIO(create_test_pdf()),
        headers={"content-type": "application/pdf"},
    )

    import uuid

    with pytest.raises(ValueError, match="Company not found"):
        await ingest_document(
            db=db_session,
            company_id=uuid.uuid4(),
            title="Unknown Company Report",
            document_type="ANNUAL_REPORT",
            file=upload,
            embedding_provider=embedding_provider,
            vector_store=vector_store,
        )


@pytest.mark.anyio
async def test_ingestion_marks_document_failed_on_extraction_error(
    db_session,
    ingestion_dependencies,
    monkeypatch,
):
    from backend.app.services.document_ingestion import (
        DocumentIngestionError,
    )

    embedding_provider, vector_store = ingestion_dependencies

    company = Company(
        name="Extraction Failure Company",
        country_code="US",
        sector="Technology",
    )

    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)

    def simulate_extraction_failure(file_path):
        raise ValueError("Simulated PDF extraction failure.")

    monkeypatch.setattr(
        document_ingestion,
        "extract_pdf_text",
        simulate_extraction_failure,
    )

    upload = UploadFile(
        filename="annual_report.pdf",
        file=BytesIO(create_test_pdf()),
        headers={"content-type": "application/pdf"},
    )

    with pytest.raises(DocumentIngestionError):
        await ingest_document(
            db=db_session,
            company_id=company.id,
            title="Extraction Failure Report",
            document_type="ANNUAL_REPORT",
            file=upload,
            embedding_provider=embedding_provider,
            vector_store=vector_store,
        )

    document = (
        db_session.query(
            __import__(
                "backend.app.models",
                fromlist=["Document"],
            ).Document
        )
        .filter(
            __import__(
                "backend.app.models",
                fromlist=["Document"],
            ).Document.company_id == company.id
        )
        .one()
    )

    assert document.processing_status == "FAILED"
    assert document.total_chunks == 0


@pytest.mark.anyio
async def test_ingestion_marks_document_failed_on_embedding_error(
    db_session,
    ingestion_dependencies,
    monkeypatch,
):
    from backend.app.services.document_ingestion import (
        DocumentIngestionError,
    )
    from backend.app.models import Document

    embedding_provider, vector_store = ingestion_dependencies

    company = Company(
        name="Embedding Failure Company",
        country_code="US",
        sector="Technology",
    )

    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)

    def simulate_embedding_failure(texts):
        raise RuntimeError("Simulated embedding provider failure.")

    monkeypatch.setattr(
        embedding_provider,
        "embed_texts",
        simulate_embedding_failure,
    )

    upload = UploadFile(
        filename="annual_report.pdf",
        file=BytesIO(create_test_pdf()),
        headers={"content-type": "application/pdf"},
    )

    with pytest.raises(DocumentIngestionError):
        await ingest_document(
            db=db_session,
            company_id=company.id,
            title="Embedding Failure Report",
            document_type="ANNUAL_REPORT",
            file=upload,
            embedding_provider=embedding_provider,
            vector_store=vector_store,
        )

    document = (
        db_session.query(Document)
        .filter(Document.company_id == company.id)
        .one()
    )

    assert document.processing_status == "FAILED"
    assert document.total_chunks == 0
    assert not vector_store.collection_exists("investiq_documents")


@pytest.mark.anyio
async def test_ingestion_marks_document_failed_on_qdrant_error(
    db_session,
    ingestion_dependencies,
    monkeypatch,
):
    from backend.app.services.document_ingestion import (
        DocumentIngestionError,
    )
    from backend.app.models import Document

    embedding_provider, vector_store = ingestion_dependencies

    company = Company(
        name="Qdrant Failure Company",
        country_code="US",
        sector="Technology",
    )

    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)

    def simulate_qdrant_failure(*args, **kwargs):
        raise RuntimeError("Simulated Qdrant connection failure.")

    monkeypatch.setattr(
        vector_store,
        "upsert_vectors",
        simulate_qdrant_failure,
    )

    upload = UploadFile(
        filename="annual_report.pdf",
        file=BytesIO(create_test_pdf()),
        headers={"content-type": "application/pdf"},
    )

    with pytest.raises(DocumentIngestionError):
        await ingest_document(
            db=db_session,
            company_id=company.id,
            title="Qdrant Failure Report",
            document_type="ANNUAL_REPORT",
            file=upload,
            embedding_provider=embedding_provider,
            vector_store=vector_store,
        )

    document = (
        db_session.query(Document)
        .filter(Document.company_id == company.id)
        .one()
    )

    assert document.processing_status == "FAILED"
    assert document.total_chunks == 0
    results = vector_store.search_vectors(
        collection_name="investiq_documents",
        query_vector=embedding_provider.embed_query("Annual Revenue"),
        limit=10,
    )

    document_vectors = [
        result
        for result in results
        if result["payload"]["document_id"] == str(document.id)
    ]

    assert document_vectors == []