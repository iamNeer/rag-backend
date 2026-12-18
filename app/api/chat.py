"""Conversational RAG API."""
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Booking
from app.schemas import BookingResponse, ChatRequest, ChatResponse
from app.services import memory
from app.services.chat import handle_message

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Annotated[Session, Depends(get_db)]) -> ChatResponse:
    return handle_message(db, request.conversation_id, request.message)


@router.delete("/chat/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def reset_conversation(conversation_id: str) -> None:
    memory.clear_conversation(conversation_id)


@router.get("/bookings", response_model=list[BookingResponse])
def list_bookings(db: Annotated[Session, Depends(get_db)]) -> list[BookingResponse]:
    rows = db.query(Booking).order_by(Booking.id.desc()).all()
    return [
        BookingResponse(
            booking_id=row.id,
            name=row.name,
            email=row.email,
            booking_date=row.booking_date,
            booking_time=row.booking_time,
            status=row.status,
        )
        for row in rows
    ]