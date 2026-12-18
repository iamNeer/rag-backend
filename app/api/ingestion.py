"""Document Ingestion API."""
import shutil
import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas import ChunkStrategy, DocumentUploadResponse
from app.services.ingestion import ingest_document

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = Path("uploads")
ALLOWED_EXTENSIONS = {".pdf", ".txt"}


@router.post("", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
def upload_document(
    file: Annotated[UploadFile, File(description="A .pdf or .txt file")],
    db: Annotated[Session, Depends(get_db)],
    strategy: Annotated[ChunkStrategy, Form()] = ChunkStrategy.SENTENCE,
    chunk_size: Annotated[int, Form(ge=50, le=4000)] = 800,
    chunk_overlap: Annotated[int, Form(ge=0, le=1000)] = 100,
) -> DocumentUploadResponse:
    filename = file.filename or "upload"
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Only .pdf and .txt files are supported.")
    if chunk_overlap >= chunk_size:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "chunk_overlap must be smaller than chunk_size.")

    UPLOAD_DIR.mkdir(exist_ok=True)
    temp_path = UPLOAD_DIR / f"{uuid.uuid4().hex}{extension}"
    try:
        with temp_path.open("wb") as out:
            shutil.copyfileobj(file.file, out)

        document = ingest_document(
            db,
            file_path=temp_path,
            filename=filename,
            strategy=strategy,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    except ValueError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(error)) from error
    finally:
        temp_path.unlink(missing_ok=True)  # the text now lives in Qdrant, so remove the temp copy

    return DocumentUploadResponse(
        document_id=document.id,
        filename=document.filename,
        total_chunks=document.total_chunks,
        strategy=strategy,
        message="Document ingested successfully.",
    )