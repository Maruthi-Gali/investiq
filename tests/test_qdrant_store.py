import pytest

from backend.app.integrations.vector_store.qdrant_store import (
    QdrantVectorStore,
)


@pytest.fixture
def vector_store(tmp_path):
    store = QdrantVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    yield store

    store.close()


def test_create_collection(vector_store):
    vector_store.create_collection(
        collection_name="test_documents",
        vector_size=3,
    )

    assert vector_store.collection_exists("test_documents")


def test_create_existing_collection(vector_store):
    vector_store.create_collection("test_documents", 3)
    vector_store.create_collection("test_documents", 3)

    assert vector_store.collection_exists("test_documents")


def test_create_collection_rejects_invalid_dimensions(vector_store):
    with pytest.raises(ValueError):
        vector_store.create_collection("invalid_collection", 0)


def test_upsert_and_search_vectors(vector_store):
    vector_store.create_collection("test_documents", 3)

    vector_store.upsert_vectors(
        collection_name="test_documents",
        points=[
            {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "vector": [1.0, 0.0, 0.0],
                "payload": {
                    "document_id": "doc-1",
                    "text": "Revenue increased by 15 percent.",
                    "chunk_id": 1,
                },
            }
        ],
    )

    results = vector_store.search_vectors(
        collection_name="test_documents",
        query_vector=[1.0, 0.0, 0.0],
        limit=5,
    )

    assert len(results) == 1
    assert results[0]["id"] == "550e8400-e29b-41d4-a716-446655440001"
    assert results[0]["payload"]["document_id"] == "doc-1"


def test_delete_document_vectors(vector_store):
    vector_store.create_collection("test_documents", 3)

    vector_store.upsert_vectors(
        collection_name="test_documents",
        points=[
            {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "vector": [1.0, 0.0, 0.0],
                "payload": {
                    "document_id": "doc-1",
                    "text": "Financial report",
                },
            },
            {
                "id": "550e8400-e29b-41d4-a716-446655440002",
                "vector": [0.0, 1.0, 0.0],
                "payload": {
                    "document_id": "doc-2",
                    "text": "Annual report",
                },
            },
        ],
    )

    vector_store.delete_vectors(
        collection_name="test_documents",
        document_id="doc-1",
    )

    results = vector_store.search_vectors(
        collection_name="test_documents",
        query_vector=[1.0, 0.0, 0.0],
        limit=5,
    )

    assert len(results) == 1
    assert results[0]["payload"]["document_id"] == "doc-2"


def test_search_rejects_empty_query(vector_store):
    with pytest.raises(ValueError):
        vector_store.search_vectors(
            "test_documents",
            [],
        )


def test_search_rejects_invalid_limit(vector_store):
    with pytest.raises(ValueError):
        vector_store.search_vectors(
            "test_documents",
            [1.0, 0.0, 0.0],
            limit=0,
        )


def test_upsert_rejects_empty_points(vector_store):
    with pytest.raises(ValueError):
        vector_store.upsert_vectors(
            "test_documents",
            [],
        )