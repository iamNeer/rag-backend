from datetime import date, time
from pydantic import BaseModel, EmailStr, Field
from typing import Literal

from enum import Enum


class ChunkStrategy(str, Enum):
    FIXED = "fixed"
    SENTENCE = "sentence"
    
# Document Ingestion Schemas

class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    total_chunks: int
    strategy: ChunkStrategy
    message: str


# Chat Schemas

class ChatRequest(BaseModel):
    conversation_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    intent: Literal["question", "booking"] = "question"
    sources: list[str] = []


# Interview Booking Schemas

class BookingRequest(BaseModel):
    name: str = Field(..., min_length=2)
    email: EmailStr
    booking_date: date
    booking_time: time


class BookingResponse(BaseModel):
    booking_id: int
    name: str
    email: EmailStr
    booking_date: date
    booking_time: time
    status: str = "confirmed"