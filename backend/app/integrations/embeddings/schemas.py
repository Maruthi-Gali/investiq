from pydantic import BaseModel, Field, field_validator


class EmbeddingResponse(BaseModel):
    """Standardized response containing generated embeddings."""

    model_name: str
    dimensions: int = Field(gt=0)
    embeddings: list[list[float]]

    @field_validator("embeddings")
    @classmethod
    def validate_embedding_dimensions(cls, embeddings, info):
        dimensions = info.data.get("dimensions")

        if dimensions is not None:
            for embedding in embeddings:
                if len(embedding) != dimensions:
                    raise ValueError(
                        "Embedding vector dimensions do not match."
                    )

        return embeddings


class EmbeddingRequest(BaseModel):
    """Standardized input for embedding generation."""

    texts: list[str] = Field(min_length=1)

    @field_validator("texts")
    @classmethod
    def validate_texts(cls, texts):
        for text in texts:
            if not text.strip():
                raise ValueError(
                    "Embedding text cannot be empty."
                )

        return texts