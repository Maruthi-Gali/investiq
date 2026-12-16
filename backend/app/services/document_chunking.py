import logging

logger = logging.getLogger(__name__)

DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 200


def chunk_document_pages(
    pages: list[dict],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict]:
    """
    Split extracted PDF text into overlapping chunks.

    Preserves original PDF page numbers for source citations.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size."
        )

    full_text = []
    page_ranges = []
    current_position = 0

    for page in pages:
        page_number = page["page_number"]
        page_text = page["text"].strip()

        if not page_text:
            continue

        if not isinstance(page_number, int) or page_number < 1:
            raise ValueError("page_number must be a positive integer.")

        if full_text:
            current_position += 1

        start = current_position
        end = start + len(page_text)

        full_text.append(page_text)

        page_ranges.append({
            "page_number": page_number,
            "start": start,
            "end": end,
        })

        current_position = end

    document_text = "\n".join(full_text)

    if not document_text:
        return []

    chunks = []
    step_size = chunk_size - chunk_overlap

    start = 0

    while start < len(document_text):
        end = min(start + chunk_size, len(document_text))

        chunk_text = document_text[start:end].strip()

        if chunk_text:
            page_numbers = [
                page["page_number"]
                for page in page_ranges
                if page["start"] < end and page["end"] > start
            ]

            chunks.append({
                "chunk_id": len(chunks) + 1,
                "text": chunk_text,
                "page_numbers": page_numbers,
            })

        if end == len(document_text):
            break

        start += step_size

    logger.info(
        "Document chunking completed: characters=%s, chunks=%s",
        len(document_text),
        len(chunks),
    )

    return chunks