"""Qdrant vector store: local folder mode or server mode, chosen by config."""
import uuid
from dataclasses import dataclass
from functools import lru_cache

from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

from app.config import settings
from app.services.embeddings import embedding_dimension


@dataclass(frozen=True)
class RetrievedChunk:
    document_id: str
    filename: str
    chunk_index: int
    text: str
    score: float


@lru_cache
def get_client() -> QdrantClient:
    """Server if QDRANT_URL is set, otherwise a local folder."""
    if settings.QDRANT_URL:
        return QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
    return QdrantClient(path=settings.QDRANT_PATH)


def ensure_collection() -> None:
    """Create the collection once. Vector size must match the embedding model (384)."""
    client = get_client()
    existing = {c.name for c in client.get_collections().collections}
    if settings.QDRANT_COLLECTION not in existing:
        client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=qm.VectorParams(size=embedding_dimension(), distance=qm.Distance.COSINE),
        )


def upsert_chunks(
    document_id: str, filename: str, chunks: list[str], vectors: list[list[float]]
) -> None:
    points = [
        qm.PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={
                "document_id": document_id,
                "filename": filename,
                "chunk_index": index,
                "text": text,
            },
        )
        for index, (text, vector) in enumerate(zip(chunks, vectors))
    ]
    get_client().upsert(collection_name=settings.QDRANT_COLLECTION, points=points)


def search(query_vector: list[float], top_k: int = 4) -> list[RetrievedChunk]:
    result = get_client().query_points(
        collection_name=settings.QDRANT_COLLECTION,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    )
    return [
        RetrievedChunk(
            document_id=str(p.payload["document_id"]),
            filename=str(p.payload["filename"]),
            chunk_index=int(p.payload["chunk_index"]),
            text=str(p.payload["text"]),
            score=float(p.score),
        )
        for p in result.points
        if p.payload
    ]