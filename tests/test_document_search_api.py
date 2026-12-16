from io import BytesIO

import pymupdf

from backend.app.models import Company
from backend.app.services.document_storage import delete_document


def create_test_pdf():
    pdf = pymupdf.open()
    page = pdf.new_page()

    page.insert_text(
        (72, 72),
        "Annual revenue was 5000000 USD. Net profit was 1200000 USD.",
    )

    content = pdf.tobytes()
    pdf.close()

    return content


def create_test_company(db_session):
    company = Company(
        name="Document Search API Test Company",
        country_code="US",
        sector="Technology",
        industry="Software",
    )

    db_session.add(company)
    db_session.flush()

    return company


def test_successful_document_search(client, db_session):
    company = create_test_company(db_session)

    pdf_content = create_test_pdf()

    # Upload a document first.
    upload_response = client.post(
        "/api/v1/documents/upload",
        data={
            "company_id": str(company.id),
            "title": "Annual Financial Report",
            "document_type": "ANNUAL_REPORT",
        },
        files={
            "file": (
                "annual_report.pdf",
                BytesIO(pdf_content),
                "application/pdf",
            )
        },
    )

    assert upload_response.status_code == 201

    document_id = upload_response.json()["document_id"]

    try:
        # Search the uploaded document.
        search_response = client.post(
            "/api/v1/documents/search",
            json={
                "query": "What was the annual revenue?",
                "limit": 5,
            },
        )

        assert search_response.status_code == 200

        data = search_response.json()

        assert data["query"] == "What was the annual revenue?"
        assert data["total_results"] >= 1

        result = next(
            item
            for item in data["results"]
            if item["document_id"] == document_id
        )

        assert result["title"] == "Annual Financial Report"
        assert result["document_type"] == "ANNUAL_REPORT"
        assert "5000000 USD" in result["text"]
        assert result["page_numbers"] == [1]
        assert isinstance(result["similarity_score"], float)

    finally:
        document_response = client.get(
            f"/api/v1/documents/{document_id}"
        )

        if document_response.status_code == 200:
            storage_path = document_response.json()["storage_path"]

            if storage_path:
                delete_document(storage_path)

        client.app.state.vector_store.delete_vectors(
            collection_name="investiq_documents",
            document_id=str(document_id),
        )


def test_document_search_rejects_empty_query(client):
    response = client.post(
        "/api/v1/documents/search",
        json={
            "query": "   ",
            "limit": 5,
        },
    )

    assert response.status_code == 422


def test_document_search_rejects_invalid_limit(client):
    response = client.post(
        "/api/v1/documents/search",
        json={
            "query": "Annual revenue",
            "limit": 21,
        },
    )

    assert response.status_code == 422