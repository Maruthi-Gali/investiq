import pytest

from backend.app.integrations.embeddings.mock import MockEmbeddingProvider
from backend.app.services.document_retrieval import (
    DocumentRetrievalError,
    search_documents,
)


class MockVectorStore:

    def __init__(self):
        self.exists = True
        self.results = []
        self.received_query_vector = None
        self.received_limit = None

    def create_collection(self, collection_name, vector_size):
        pass

    def collection_exists(self, collection_name):
        return self.exists

    def upsert_vectors(self, collection_name, points):
        pass

    def search_vectors(self, collection_name, query_vector, limit=5):
        self.received_query_vector = query_vector
        self.received_limit = limit
        return self.results

    def delete_vectors(self, collection_name, document_id):
        pass

    def close(self):
        pass


@pytest.fixture
def embedding_provider():
    return MockEmbeddingProvider(dimensions=384)


@pytest.fixture
def vector_store():
    return MockVectorStore()


def test_successful_document_retrieval(
    embedding_provider,
    vector_store,
):
    vector_store.results = [
        {
            "id": "test-point-id",
            "score": 0.85,
            "payload": {
                "document_id": "12345678-1234-5678-1234-567812345678",
                "chunk_id": 0,
                "title": "Annual Report",
                "document_type": "ANNUAL_REPORT",
                "text": "Annual revenue was 5 million USD.",
                "page_numbers": [12],
            },
        }
    ]

    results = search_documents(
        query="What was the annual revenue?",
        embedding_provider=embedding_provider,
        vector_store=vector_store,
        limit=5,
    )

    assert len(results) == 1
    assert results[0]["title"] == "Annual Report"
    assert results[0]["text"] == "Annual revenue was 5 million USD."
    assert results[0]["page_numbers"] == [12]
    assert results[0]["similarity_score"] == 0.85

    assert len(vector_store.received_query_vector) == 384
    assert vector_store.received_limit == 5


def test_reject_empty_query(
    embedding_provider,
    vector_store,
):
    with pytest.raises(ValueError, match="Search query cannot be empty"):
        search_documents(
            query="   ",
            embedding_provider=embedding_provider,
            vector_store=vector_store,
        )


@pytest.mark.parametrize("limit", [0, 21, -1])
def test_reject_invalid_search_limit(
    embedding_provider,
    vector_store,
    limit,
):
    with pytest.raises(ValueError):
        search_documents(
            query="Annual revenue",
            embedding_provider=embedding_provider,
            vector_store=vector_store,
            limit=limit,
        )


def test_return_empty_results_when_collection_missing(
    embedding_provider,
    vector_store,
):
    vector_store.exists = False

    results = search_documents(
        query="Annual revenue",
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    assert results == []
    assert vector_store.received_query_vector is None


def test_skip_results_without_text(
    embedding_provider,
    vector_store,
):
    vector_store.results = [
        {
            "id": "test-point-id",
            "score": 0.75,
            "payload": {
                "document_id": "12345678-1234-5678-1234-567812345678",
            },
        }
    ]

    results = search_documents(
        query="Annual revenue",
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    assert results == []


def test_wrap_vector_store_errors(
    embedding_provider,
    vector_store,
):
    def failing_search(*args, **kwargs):
        raise RuntimeError("Simulated Qdrant failure")

    vector_store.search_vectors = failing_search

    with pytest.raises(
        DocumentRetrievalError,
        match="Unable to retrieve relevant documents",
    ):
        search_documents(
            query="Annual revenue",
            embedding_provider=embedding_provider,
            vector_store=vector_store,
        )