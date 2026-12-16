import pytest
from pydantic import ValidationError

from backend.app.integrations.embeddings.schemas import (
    EmbeddingRequest,
    EmbeddingResponse,
)


def test_embedding_request_accepts_valid_texts():
    request = EmbeddingRequest(
        texts=["Annual financial report", "Quarterly revenue growth"]
    )

    assert len(request.texts) == 2


def test_embedding_request_rejects_empty_list():
    with pytest.raises(ValidationError):
        EmbeddingRequest(texts=[])


def test_embedding_request_rejects_blank_text():
    with pytest.raises(ValidationError):
        EmbeddingRequest(texts=["   "])


def test_embedding_response_accepts_valid_dimensions():
    response = EmbeddingResponse(
        model_name="test-model",
        dimensions=3,
        embeddings=[
            [0.1, 0.2, 0.3],
            [0.4, 0.5, 0.6],
        ],
    )

    assert response.dimensions == 3
    assert len(response.embeddings) == 2


def test_embedding_response_rejects_incorrect_dimensions():
    with pytest.raises(ValidationError):
        EmbeddingResponse(
            model_name="test-model",
            dimensions=3,
            embeddings=[[0.1, 0.2]],
        )