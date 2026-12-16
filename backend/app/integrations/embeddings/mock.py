from backend.app.integrations.embeddings.base import EmbeddingProvider


class MockEmbeddingProvider(EmbeddingProvider):
    """
    Development-only mock embedding provider.

    This provider generates deterministic test vectors.
    It does not generate meaningful semantic embeddings.
    """

    def __init__(self, dimensions: int = 384):
        if dimensions <= 0:
            raise ValueError("Embedding dimensions must be positive.")

        self._dimensions = dimensions

    @property
    def model_name(self) -> str:
        return "mock-embedding-model"

    @property
    def dimensions(self) -> int:
        return self._dimensions

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            raise ValueError("At least one text is required.")

        return [self._generate_vector(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        if not text.strip():
            raise ValueError("Query text cannot be empty.")

        return self._generate_vector(text)

    def _generate_vector(self, text: str) -> list[float]:
        import hashlib

        if not text.strip():
            raise ValueError("Embedding text cannot be empty.")

        vector = []

        for index in range(self.dimensions):
            value = hashlib.sha256(
                f"{text}:{index}".encode("utf-8")
            ).digest()[0]

            vector.append(value / 255.0)

        return vector