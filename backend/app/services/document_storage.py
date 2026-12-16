import hashlib
import logging
from pathlib import Path
from uuid import uuid4

import pymupdf
from fastapi import UploadFile

logger = logging.getLogger(__name__)

# Project root: C:\Projects\investiq
PROJECT_ROOT = Path(__file__).resolve().parents[3]

DOCUMENT_STORAGE_DIR = PROJECT_ROOT / "storage" / "documents"

MAX_DOCUMENT_SIZE = 25 * 1024 * 1024  # 25 MB

ALLOWED_FILE_TYPES = {
    ".pdf",
}


class DocumentStorageError(Exception):
    """Raised when document storage operations fail."""


class DuplicateDocumentError(DocumentStorageError):
    """Raised when a document already exists."""


def validate_pdf_file(file: UploadFile) -> None:
    """
    Validate the uploaded file extension and content type.
    """

    filename = file.filename or ""

    if Path(filename).suffix.lower() not in ALLOWED_FILE_TYPES:
        raise ValueError("Only PDF documents are supported.")

    if file.content_type != "application/pdf":
        raise ValueError("Uploaded file must have PDF content type.")


async def calculate_file_hash(file: UploadFile) -> tuple[str, bytes]:
    """
    Calculate SHA-256 hash without loading an unlimited file into memory.
    """

    sha256 = hashlib.sha256()
    content = bytearray()

    while True:
        chunk = await file.read(1024 * 1024)

        if not chunk:
            break

        content.extend(chunk)

        if len(content) > MAX_DOCUMENT_SIZE:
            raise ValueError(
                "Document exceeds the maximum allowed size of 25 MB."
            )

        sha256.update(chunk)

    if not content:
        raise ValueError("Uploaded document is empty.")

    return sha256.hexdigest(), bytes(content)


def validate_pdf_content(content: bytes) -> None:
    """
    Validate PDF signature and ensure the document can be opened.
    """

    if not content.startswith(b"%PDF-"):
        raise ValueError("Uploaded file is not a valid PDF.")

    try:
        with pymupdf.open(stream=content, filetype="pdf") as pdf:
            if pdf.page_count == 0:
                raise ValueError("PDF contains no pages.")

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError("PDF file is corrupted or unreadable.") from exc


def save_document(
    content: bytes,
    file_hash: str,
    original_filename: str,
) -> str:
    """
    Save the PDF using a generated UUID filename.

    Returns the relative storage path.
    """

    DOCUMENT_STORAGE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    safe_filename = f"{uuid4()}.pdf"

    destination = DOCUMENT_STORAGE_DIR / safe_filename

    try:
        with destination.open("xb") as document_file:
            document_file.write(content)

    except OSError as exc:
        logger.exception("Failed to save uploaded document.")
        raise DocumentStorageError(
            "Unable to save document."
        ) from exc

    relative_path = destination.relative_to(
        PROJECT_ROOT
    )

    logger.info(
        "Document stored successfully: filename=%s, hash=%s",
        original_filename,
        file_hash,
    )

    return relative_path.as_posix()


def delete_document(storage_path: str) -> None:
    """
    Delete a stored document safely within the document storage directory.
    """

    storage_root = DOCUMENT_STORAGE_DIR.resolve()

    document_path = (
        PROJECT_ROOT / storage_path
    ).resolve()

    if not document_path.is_relative_to(storage_root):
        raise ValueError("Invalid document storage path.")

    if document_path.is_file():
        document_path.unlink()

        logger.info(
            "Deleted stored document: %s",
            storage_path,
        )