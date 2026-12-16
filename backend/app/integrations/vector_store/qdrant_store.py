import logging
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient, models

from backend.app.integrations.vector_store.base import VectorStore

logger = logging.getLogger(__name__)


class QdrantVectorStore(VectorStore):

    def __init__(self, storage_path: str):
        path = Path(storage_path)
        path.mkdir(parents=True, exist_ok=True)

        self.client = QdrantClient(path=str(path))

        logger.info(
            "Qdrant local storage initialized: path=%s",
            path.resolve(),
        )

    def create_collection(
        self,
        collection_name: str,
        vector_size: int,
    ) -> None:
        if vector_size <= 0:
            raise ValueError("Vector size must be positive.")

        if self.collection_exists(collection_name):
            logger.info(
                "Qdrant collection already exists: %s",
                collection_name,
            )
            return

        self.client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE,
            ),
        )

        logger.info(
            "Qdrant collection created: %s",
            collection_name,
        )

    def collection_exists(
        self,
        collection_name: str,
    ) -> bool:
        return self.client.collection_exists(
            collection_name=collection_name
        )

    def upsert_vectors(
        self,
        collection_name: str,
        points: list[dict[str, Any]],
    ) -> None:
        if not points:
            raise ValueError("At least one vector point is required.")

        qdrant_points = [
            models.PointStruct(
                id=point["id"],
                vector=point["vector"],
                payload=point.get("payload", {}),
            )
            for point in points
        ]

        self.client.upsert(
            collection_name=collection_name,
            points=qdrant_points,
            wait=True,
        )

    def search_vectors(
        self,
        collection_name: str,
        query_vector: list[float],
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        if not query_vector:
            raise ValueError("Query vector cannot be empty.")

        if limit <= 0:
            raise ValueError("Search limit must be positive.")

        results = self.client.query_points(
            collection_name=collection_name,
            query=query_vector,
            limit=limit,
            with_payload=True,
        ).points

        return [
            {
                "id": str(result.id),
                "score": result.score,
                "payload": result.payload,
            }
            for result in results
        ]

    def delete_vectors(
        self,
        collection_name: str,
        document_id: str,
    ) -> None:
        self.client.delete(
            collection_name=collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(
                                value=document_id
                            ),
                        )
                    ]
                )
            ),
            wait=True,
        )

    def close(self) -> None:
        self.client.close()
        logger.info("Qdrant client connection closed.")