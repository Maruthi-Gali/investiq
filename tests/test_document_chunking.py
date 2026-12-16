import pytest

from backend.app.services.document_chunking import (
    chunk_document_pages,
)


def test_chunk_document_pages():
    pages = [
        {
            "page_number": 1,
            "text": "A" * 800,
        },
        {
            "page_number": 2,
            "text": "B" * 800,
        },
    ]

    chunks = chunk_document_pages(
        pages,
        chunk_size=1000,
        chunk_overlap=200,
    )

    assert len(chunks) == 2

    for chunk in chunks:
        assert len(chunk["text"]) <= 1000
        assert chunk["chunk_id"] is not None
        assert chunk["page_numbers"]


def test_chunk_document_preserves_page_numbers():
    pages = [
        {"page_number": 1, "text": "Revenue increased."},
        {"page_number": 2, "text": "Profit also increased."},
    ]

    chunks = chunk_document_pages(
        pages,
        chunk_size=100,
        chunk_overlap=10,
    )

    assert len(chunks) == 1
    assert chunks[0]["page_numbers"] == [1, 2]


def test_empty_document_returns_empty_list():
    pages = [
        {"page_number": 1, "text": ""},
        {"page_number": 2, "text": "   "},
    ]

    chunks = chunk_document_pages(pages)

    assert chunks == []


def test_invalid_chunk_size():
    pages = [{"page_number": 1, "text": "Sample text"}]

    with pytest.raises(ValueError):
        chunk_document_pages(pages, chunk_size=0)


def test_negative_chunk_overlap():
    pages = [{"page_number": 1, "text": "Sample text"}]

    with pytest.raises(ValueError):
        chunk_document_pages(
            pages,
            chunk_size=100,
            chunk_overlap=-1,
        )


def test_overlap_must_be_smaller_than_chunk_size():
    pages = [{"page_number": 1, "text": "Sample text"}]

    with pytest.raises(ValueError):
        chunk_document_pages(
            pages,
            chunk_size=100,
            chunk_overlap=100,
        )