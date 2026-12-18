"""Turn text into embedding vectors using a local sentence-transformers model."""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.config import settings


@lru_cache
def _model() -> SentenceTransformer:
    """Load the model once and reuse it (loading is slow)."""
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Return one normalized vector per input text."""
    vectors = _model().encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def embedding_dimension() -> int:
    """Number of values in each vector (needed when creating the Qdrant collection)."""
    return len(embed_texts(["dimension probe"])[0])