from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """
    Abstract interface for text embedding providers.

    Every embedding provider must implement the methods
    defined by this interface.
    """

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the embedding model name."""
        raise NotImplementedError

    @property
    @abstractmethod
    def dimensions(self) -> int:
        """Return the embedding vector dimensions."""
        raise NotImplementedError

    @abstractmethod
    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """
        Generate embeddings for multiple text inputs.

        Args:
            texts: List of document text chunks.

        Returns:
            List of numerical embedding vectors.
        """
        raise NotImplementedError

    @abstractmethod
    def embed_query(
        self,
        text: str,
    ) -> list[float]:
        """
        Generate an embedding for a search query.

        Args:
            text: User's search question.

        Returns:
            A numerical embedding vector.
        """
        raise NotImplementedError