
import pytest
from pydantic import ValidationError

from app.schemas import (
    BookingRequest,
    ChatRequest,
    ChatResponse,
    ChunkStrategy,
)


def test_valid_chat_request():
    request = ChatRequest(
        conversation_id="test-123",
        message="Explain RAG",
    )
    assert request.conversation_id == "test-123"
    assert request.message == "Explain RAG"


@pytest.mark.parametrize("field,value", [
    ("conversation_id", ""),
    ("message", ""),
])
def test_chat_request_rejects_empty_fields(field, value):
    data = {
        "conversation_id": "test-123",
        "message": "Hello",
    }
    data[field] = value

    with pytest.raises(ValidationError):
        ChatRequest(**data)


def test_chat_response():
    response = ChatResponse(
        conversation_id="test-123",
        answer="RAG retrieves relevant documents.",
    )
    assert response.intent == "question"
    assert response.sources == []


def test_valid_booking_request():
    booking = BookingRequest(
        name="Test User",
        email="test@example.com",
        booking_date="2026-12-28",
        booking_time="14:30:00",
    )
    assert booking.name == "Test User"
    assert booking.email == "test@example.com"


def test_booking_rejects_invalid_email():
    with pytest.raises(ValidationError):
        BookingRequest(
            name="Test User",
            email="invalid-email",
            booking_date="2026-12-28",
            booking_time="14:30:00",
        )


def test_chunking_strategies():
    assert ChunkStrategy.FIXED.value == "fixed"
    assert ChunkStrategy.SENTENCE.value == "sentence"
