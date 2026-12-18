from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import chat, ingestion
from app.db.database import init_db


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()  # create the SQL tables on startup
    yield


app = FastAPI(
    title="Palm Mind AI - Document Chatbot",
    description="AI-powered document chatbot using Retrieval-Augmented Generation",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(ingestion.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")


@app.get("/")
def home() -> dict[str, str]:
    return {
        "message": "Welcome to Palm Mind AI Document Chatbot",
        "status": "Running",
    }