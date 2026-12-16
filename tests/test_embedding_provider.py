import pytest

from backend.app.integrations.embeddings.mock import MockEmbeddingProvider


def test_mock_provider_returns_correct_dimensions():
    provider = MockEmbeddingProvider(dimensions=384)

    embeddings = provider.embed_texts(["Financial report"])

    assert len(embeddings) == 1
    assert len(embeddings[0]) == 384


def test_mock_provider_embeds_multiple_texts():
    provider = MockEmbeddingProvider(dimensions=128)

    embeddings = provider.embed_texts(
        ["Annual report", "Quarterly revenue"]
    )

    assert len(embeddings) == 2
    assert all(len(vector) == 128 for vector in embeddings)


def test_mock_provider_generates_deterministic_embeddings():
    provider = MockEmbeddingProvider(dimensions=64)

    first = provider.embed_query("Revenue growth")
    second = provider.embed_query("Revenue growth")

    assert first == second


def test_mock_provider_query_matches_document_embedding():
    provider = MockEmbeddingProvider(dimensions=64)

    document_embedding = provider.embed_texts(
        ["Revenue growth"]
    )[0]

    query_embedding = provider.embed_query("Revenue growth")

    assert document_embedding == query_embedding


def test_mock_provider_rejects_empty_text_list():
    provider = MockEmbeddingProvider()

    with pytest.raises(ValueError):
        provider.embed_texts([])


def test_mock_provider_rejects_blank_query():
    provider = MockEmbeddingProvider()

    with pytest.raises(ValueError):
        provider.embed_query("   ")


def test_mock_provider_rejects_invalid_dimensions():
    with pytest.raises(ValueError):
        MockEmbeddingProvider(dimensions=0)


def test_mock_provider_returns_model_name():
    provider = MockEmbeddingProvider()

    assert provider.model_name == "mock-embedding-model"