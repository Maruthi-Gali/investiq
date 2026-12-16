from io import BytesIO
from uuid import uuid4

import pymupdf

from backend.app.models import Company, Document
from backend.app.services.document_storage import delete_document


def create_test_pdf():
    pdf = pymupdf.open()
    page = pdf.new_page()

    page.insert_text(
        (72, 72),
        "Annual Revenue: 5000000 USD. Net Profit: 1200000 USD.",
    )

    content = pdf.tobytes()
    pdf.close()

    return content


def create_test_company(db_session):
    company = Company(
        name="Document API Test Company",
        country_code="US",
        sector="Technology",
        industry="Software",
    )

    db_session.add(company)
    db_session.flush()

    return company


def upload_test_document(client, company_id, content=None):
    if content is None:
        content = create_test_pdf()

    return client.post(
        "/api/v1/documents/upload",
        data={
            "company_id": str(company_id),
            "title": "Test Annual Report",
            "document_type": "ANNUAL_REPORT",
        },
        files={
            "file": (
                "annual_report.pdf",
                BytesIO(content),
                "application/pdf",
            )
        },
    )


def cleanup_uploaded_document(client, document_id):
    document = client.get(
        f"/api/v1/documents/{document_id}"
    )

    if document.status_code == 200:
        storage_path = document.json()["storage_path"]

        if storage_path:
            delete_document(storage_path)

    client.app.state.vector_store.delete_vectors(
        collection_name="investiq_documents",
        document_id=str(document_id),
    )


def test_successful_document_upload(client, db_session):
    company = create_test_company(db_session)

    response = upload_test_document(
        client,
        company.id,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["processing_status"] == "COMPLETED"
    assert data["total_chunks"] > 0
    assert data["message"] == (
        "Document uploaded and processed successfully."
    )

    document = db_session.get(
        Document,
        data["document_id"],
    )

    assert document is not None
    assert document.company_id == company.id

    cleanup_uploaded_document(
        client,
        data["document_id"],
    )


def test_duplicate_document_upload(client, db_session):
    company = create_test_company(db_session)

    # Generate the PDF only once.
    pdf_content = create_test_pdf()

    # First upload.
    first_response = upload_test_document(
        client,
        company.id,
        content=pdf_content,
    )

    assert first_response.status_code == 201

    # Upload exactly the same PDF bytes again.
    second_response = upload_test_document(
        client,
        company.id,
        content=pdf_content,
    )

    assert second_response.status_code == 409

    cleanup_uploaded_document(
        client,
        first_response.json()["document_id"],
    )

def test_upload_document_for_unknown_company(client):
    response = upload_test_document(
        client,
        uuid4(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["message"] == "Company not found."


def test_upload_invalid_pdf(client, db_session):
    company = create_test_company(db_session)

    response = upload_test_document(
        client,
        company.id,
        content=b"This is not a PDF document.",
    )

    assert response.status_code == 422


def test_get_document(client, db_session):
    company = create_test_company(db_session)

    upload_response = upload_test_document(
        client,
        company.id,
    )

    assert upload_response.status_code == 201

    document_id = upload_response.json()["document_id"]

    response = client.get(
        f"/api/v1/documents/{document_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == document_id
    assert data["company_id"] == str(company.id)
    assert data["title"] == "Test Annual Report"
    assert data["document_type"] == "ANNUAL_REPORT"
    assert data["processing_status"] == "COMPLETED"

    cleanup_uploaded_document(
        client,
        document_id,
    )


def test_get_nonexistent_document(client):
    response = client.get(
        f"/api/v1/documents/{uuid4()}"
    )

    assert response.status_code == 404