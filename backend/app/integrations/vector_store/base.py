from abc import ABC, abstractmethod
from typing import Any


class VectorStore(ABC):

    @abstractmethod
    def create_collection(
        self,
        collection_name: str,
        vector_size: int,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def collection_exists(
        self,
        collection_name: str,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    def upsert_vectors(
        self,
        collection_name: str,
        points: list[dict[str, Any]],
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def search_vectors(
        self,
        collection_name: str,
        query_vector: list[float],
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def delete_vectors(
        self,
        collection_name: str,
        document_id: str,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        raise NotImplementedError