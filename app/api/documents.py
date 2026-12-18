
"""Document ingestion API."""

import tempfile
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Document
from app.schemas import ChunkStrategy, DocumentUploadResponse
from app.services.chunking import chunk_text
from app.services.embeddings import embed_texts
from app.services.extraction import extract_text
from app.services.vector_store import ensure_collection, upsert_chunks

router = APIRouter(prefix="/api/v1/documents", tags=["Documents"])

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload", response_model=DocumentUploadResponse)
def upload_document(
    file: UploadFile = File(...),
    strategy: ChunkStrategy = Form(ChunkStrategy.FIXED),
    chunk_size: int = Form(800, gt=0, le=5000),
    chunk_overlap: int = Form(100, ge=0),
    db: Session = Depends(get_db),
) -> DocumentUploadResponse:

    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    filename = Path(file.filename).name
    extension = Path(filename).suffix.lower()

    if extension not in {".pdf", ".txt"}:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported.",
        )

    if chunk_overlap >= chunk_size:
        raise HTTPException(
            status_code=400,
            detail="Chunk overlap must be smaller than chunk size.",
        )

    content = file.file.read()

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB.",
        )

    document_id = str(uuid.uuid4())

    try:
        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=extension,
                delete=False,
            ) as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name

            extracted_text = extract_text(temp_path)

        finally:
            if temp_path and Path(temp_path).exists():
                Path(temp_path).unlink()

        chunks = chunk_text(
            text=extracted_text,
            strategy=strategy,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No text chunks could be generated.",
            )

        vectors = embed_texts(chunks)

        ensure_collection()

        upsert_chunks(
            document_id=document_id,
            filename=filename,
            chunks=chunks,
            vectors=vectors,
        )

        document = Document(
            id=document_id,
            filename=filename,
            strategy=strategy.value,
            total_chunks=len(chunks),
        )

        db.add(document)
        db.commit()

        return DocumentUploadResponse(
            document_id=document_id,
            filename=filename,
            total_chunks=len(chunks),
            strategy=strategy,
            message="Document uploaded and indexed successfully.",
        )

    except HTTPException:
        raise

    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Document ingestion failed: {str(exc)}",
        ) from exc
