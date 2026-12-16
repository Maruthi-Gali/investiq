import logging
from pathlib import Path

import pymupdf

logger = logging.getLogger(__name__)


class PDFExtractionError(Exception):
    """Raised when PDF text extraction fails."""


def extract_pdf_text(file_path: str | Path) -> list[dict]:
    """
    Extract text from a PDF while preserving page numbers.

    Returns:
        List of dictionaries containing page number and extracted text.
    """

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"PDF file not found: {path}"
        )

    extracted_pages = []

    total_pages = 0

    try:
        with pymupdf.open(path) as pdf:

            total_pages = pdf.page_count

            if pdf.page_count == 0:
                raise PDFExtractionError(
                    "PDF contains no pages."
                )

            for page_number, page in enumerate(pdf, start=1):

                page_text = page.get_text("text").strip()

                if page_text:
                    extracted_pages.append(
                        {
                            "page_number": page_number,
                            "text": page_text,
                        }
                    )

        if not extracted_pages:
            raise PDFExtractionError(
                "No extractable text found. "
                "The PDF may require OCR."
            )

        logger.info(
            "PDF text extraction completed: "
            "file=%s, pages=%s, extracted_pages=%s",
            path.name,
            total_pages,
            len(extracted_pages),
            )

        return extracted_pages

    except PDFExtractionError:
        raise

    except Exception as exc:
        logger.exception(
            "PDF extraction failed: %s",
            path.name,
        )

        raise PDFExtractionError(
            "Unable to extract PDF text."
        ) from exc