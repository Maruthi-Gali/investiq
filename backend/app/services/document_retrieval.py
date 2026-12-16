import logging
from typing import Any

from backend.app.core.config import get_settings
from backend.app.integrations.embeddings.base import EmbeddingProvider
from backend.app.integrations.vector_store.base import VectorStore

logger = logging.getLogger(__name__)


class DocumentRetrievalError(Exception):
    """Raised when document retrieval fails."""


def search_documents(
    query: str,
    embedding_provider: EmbeddingProvider,
    vector_store: VectorStore,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """
    Retrieve relevant document chunks using vector similarity search.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit <= 0 or limit > 20:
        raise ValueError("Search limit must be between 1 and 20.")

    settings = get_settings()
    collection_name = settings.QDRANT_COLLECTION_NAME

    try:
        # Step 1: Generate query embedding.
        query_vector = embedding_provider.embed_query(query.strip())

        # Step 2: Validate embedding dimensions.
        if len(query_vector) != embedding_provider.dimensions:
            raise DocumentRetrievalError(
                "Query embedding dimensions do not match the provider configuration."
            )

        if len(query_vector) != settings.QDRANT_VECTOR_SIZE:
            raise DocumentRetrievalError(
                "Query embedding dimensions do not match the Qdrant collection configuration."
            )

        # Step 3: Check whether the collection exists.
        if not vector_store.collection_exists(collection_name):
            logger.info(
                "Document retrieval skipped: collection does not exist."
            )
            return []

        # Step 4: Search Qdrant.
        search_results = vector_store.search_vectors(
            collection_name=collection_name,
            query_vector=query_vector,
            limit=limit,
        )

        # Step 5: Extract document chunks and metadata.
        retrieved_chunks = []

        for result in search_results:
            payload = result.get("payload") or {}

            text = payload.get("text")

            if not text:
                continue

            retrieved_chunks.append(
                {
                    "document_id": payload.get("document_id"),
                    "chunk_id": payload.get("chunk_id"),
                    "title": payload.get("title"),
                    "document_type": payload.get("document_type"),
                    "text": text,
                    "page_numbers": payload.get("page_numbers", []),
                    "similarity_score": result.get("score"),
                }
            )

        logger.info(
            "Document retrieval completed: results=%s, model=%s",
            len(retrieved_chunks),
            embedding_provider.model_name,
        )

        return retrieved_chunks

    except (ValueError, DocumentRetrievalError):
        raise

    except Exception as exc:
        logger.exception("Document retrieval failed.")

        raise DocumentRetrievalError(
            "Unable to retrieve relevant documents."
        ) from exc