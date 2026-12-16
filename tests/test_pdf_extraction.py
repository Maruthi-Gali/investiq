import pymupdf
import pytest

from backend.app.services.pdf_extraction import (
    extract_pdf_text,
    PDFExtractionError,
)


def create_test_pdf(file_path, pages):
    """Create a temporary PDF for testing."""

    pdf = pymupdf.open()

    for page_text in pages:
        page = pdf.new_page()

        if page_text:
            page.insert_text(
                (72, 72),
                page_text,
            )

    pdf.save(file_path)
    pdf.close()


def test_extract_pdf_text(tmp_path):
    pdf_path = tmp_path / "financial_report.pdf"

    create_test_pdf(
        pdf_path,
        [
            "Annual Revenue: 5000000 USD",
            "Net Profit: 1200000 USD",
        ],
    )

    result = extract_pdf_text(pdf_path)

    assert len(result) == 2
    assert result[0]["page_number"] == 1
    assert result[1]["page_number"] == 2

    assert "Annual Revenue" in result[0]["text"]
    assert "Net Profit" in result[1]["text"]


def test_extract_pdf_preserves_original_page_numbers(tmp_path):
    pdf_path = tmp_path / "report_with_blank_page.pdf"

    create_test_pdf(
        pdf_path,
        [
            "Page one financial data",
            "",
            "Page three financial data",
        ],
    )

    result = extract_pdf_text(pdf_path)

    assert len(result) == 2
    assert result[0]["page_number"] == 1
    assert result[1]["page_number"] == 3


def test_extract_nonexistent_pdf(tmp_path):
    pdf_path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        extract_pdf_text(pdf_path)


def test_extract_pdf_without_text(tmp_path):
    pdf_path = tmp_path / "blank.pdf"

    create_test_pdf(
        pdf_path,
        [""],
    )

    with pytest.raises(PDFExtractionError):
        extract_pdf_text(pdf_path)


def test_extract_corrupted_pdf(tmp_path):
    pdf_path = tmp_path / "corrupted.pdf"

    pdf_path.write_bytes(
        b"This is not a valid PDF document."
    )

    with pytest.raises(PDFExtractionError):
        extract_pdf_text(pdf_path)