import hashlib
from io import BytesIO

import pytest
from fastapi import UploadFile

from backend.app.services import document_storage
from backend.app.services.document_storage import (
    DocumentStorageError,
    calculate_file_hash,
    delete_document,
    save_document,
    validate_pdf_content,
    validate_pdf_file,
)


def create_upload_file(
    filename="report.pdf",
    content=b"%PDF-test-content",
    content_type="application/pdf",
):
    return UploadFile(
        filename=filename,
        file=BytesIO(content),
        headers={"content-type": content_type},
    )


def test_validate_pdf_file():
    upload = create_upload_file()

    validate_pdf_file(upload)


def test_reject_invalid_file_extension():
    upload = create_upload_file(
        filename="report.docx",
    )

    with pytest.raises(ValueError):
        validate_pdf_file(upload)


def test_reject_invalid_content_type():
    upload = create_upload_file(
        content_type="application/octet-stream",
    )

    with pytest.raises(ValueError):
        validate_pdf_file(upload)


@pytest.mark.anyio
async def test_calculate_file_hash():
    content = b"Financial report content"

    upload = create_upload_file(content=content)

    file_hash, file_content = await calculate_file_hash(upload)

    expected_hash = hashlib.sha256(content).hexdigest()

    assert file_hash == expected_hash
    assert file_content == content


@pytest.mark.anyio
async def test_reject_empty_upload():
    upload = create_upload_file(content=b"")

    with pytest.raises(ValueError):
        await calculate_file_hash(upload)


@pytest.mark.anyio
async def test_reject_oversized_upload(monkeypatch):
    monkeypatch.setattr(
        document_storage,
        "MAX_DOCUMENT_SIZE",
        10,
    )

    upload = create_upload_file(
        content=b"A" * 11,
    )

    with pytest.raises(ValueError):
        await calculate_file_hash(upload)


def test_validate_pdf_content():
    import pymupdf

    pdf = pymupdf.open()
    pdf.new_page()

    content = pdf.tobytes()
    pdf.close()

    validate_pdf_content(content)


def test_reject_invalid_pdf_signature():
    with pytest.raises(ValueError):
        validate_pdf_content(b"Not a PDF")


def test_reject_corrupted_pdf():
    with pytest.raises(ValueError):
        validate_pdf_content(b"%PDF-corrupted-content")


def test_save_document_and_delete_document(tmp_path, monkeypatch):
    storage_dir = tmp_path / "storage" / "documents"

    monkeypatch.setattr(
        document_storage,
        "PROJECT_ROOT",
        tmp_path,
    )

    monkeypatch.setattr(
        document_storage,
        "DOCUMENT_STORAGE_DIR",
        storage_dir,
    )

    content = b"%PDF-test-content"

    relative_path = save_document(
        content,
        "test-hash",
        "financial_report.pdf",
    )

    saved_file = tmp_path / relative_path

    assert saved_file.exists()
    assert saved_file.read_bytes() == content

    delete_document(relative_path)

    assert not saved_file.exists()


def test_reject_path_traversal(tmp_path, monkeypatch):
    storage_dir = tmp_path / "storage" / "documents"

    monkeypatch.setattr(
        document_storage,
        "PROJECT_ROOT",
        tmp_path,
    )

    monkeypatch.setattr(
        document_storage,
        "DOCUMENT_STORAGE_DIR",
        storage_dir,
    )

    outside_file = tmp_path / "outside.pdf"
    outside_file.write_bytes(b"test")

    with pytest.raises(ValueError):
        delete_document("outside.pdf")

    assert outside_file.exists()