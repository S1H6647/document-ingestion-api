"""Create the Qdrant collection and store chunk vectors."""

import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from app import config

# One shared client for the whole app.
_client: QdrantClient | None = None


# Create (or reuse) the shared Qdrant client.
def get_client() -> QdrantClient:
    """Return the global Qdrant client, creating it on first use."""
    global _client
    if _client is None:
        _client = QdrantClient(url=config.QDRANT_URL, api_key=config.QDRANT_API_KEY or None)
    return _client


# Create the collection if it is missing.
def ensure_collection() -> None:
    """Create the documents collection with cosine distance if needed."""
    client = get_client()
    if not client.collection_exists(config.QDRANT_COLLECTION):
        client.create_collection(
            collection_name=config.QDRANT_COLLECTION,
            vectors_config=VectorParams(
                size=config.EMBEDDING_DIMENSION, distance=Distance.COSINE
            ),
        )


# Store every chunk as one Qdrant point.
def store_chunks(
    document_id: str, filename: str, chunks: list[str], vectors: list[list[float]]
) -> None:
    """Upsert each chunk with its vector and payload into Qdrant."""
    points = [
        PointStruct(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{document_id}:{index}")),
            vector=vector,
            payload={
                "document_id": document_id,
                "chunk_index": index,
                "text": chunk,
                "filename": filename,
            },
        )
        for index, (chunk, vector) in enumerate(zip(chunks, vectors))
    ]
    get_client().upsert(collection_name=config.QDRANT_COLLECTION, points=points)
