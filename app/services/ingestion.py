"""Document ingestion pipeline: extract -> chunk -> embed -> store -> save metadata."""
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import Document
from app.schemas import ChunkStrategy
from app.services import vector_store
from app.services.chunking import chunk_text
from app.services.embeddings import embed_texts
from app.services.extraction import extract_text


def ingest_document(
    db: Session,
    *,
    file_path: Path,
    filename: str,
    strategy: ChunkStrategy,
    chunk_size: int,
    chunk_overlap: int,
) -> Document:
    """Run the full pipeline for one file and return the saved Document row."""
    text = extract_text(str(file_path))
    chunks = chunk_text(text, strategy, chunk_size, chunk_overlap)
    if not chunks:
        raise ValueError("The document produced no chunks.")

    vectors = embed_texts(chunks)
    document_id = str(uuid.uuid4())

    vector_store.ensure_collection()
    vector_store.upsert_chunks(document_id, filename, chunks, vectors)

    document = Document(
        id=document_id,
        filename=filename,
        strategy=strategy.value,
        total_chunks=len(chunks),
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document