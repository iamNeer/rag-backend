# Chat orchestrator: routes each message to booking or RAG and saves memory.

from sqlalchemy.orm import Session

from app.schemas import ChatResponse
from app.services import booking, memory, rag


def handle_message(db: Session, conversation_id: str, message: str) -> ChatResponse:
    history = memory.get_chat_history(conversation_id)
    state = memory.get_booking_state(conversation_id)
    in_booking = bool(state)  # a booking is in progress if we stored a state

    if in_booking and booking.wants_cancel(message):
        memory.clear_booking_state(conversation_id)
        reply, intent, sources = "Okay, I cancelled the booking. How else can I help?", "question", []

    elif in_booking or booking.wants_booking(message):
        state = booking.update_state({"active": True, **state}, message)
        missing = booking.next_missing(state)
        if missing is not None:
            memory.set_booking_state(conversation_id, state)
            reply = booking.QUESTIONS[missing]
        else:
            saved = booking.save_booking(db, conversation_id, state)
            memory.clear_booking_state(conversation_id)
            reply = (
                f"You're booked, {saved.name}! Interview on {saved.booking_date} "
                f"at {saved.booking_time.strftime('%H:%M')}. Confirmation for {saved.email}."
            )
        intent, sources = "booking", []

    else:
        reply, chunks = rag.answer(message, history)
        intent, sources = "question", sorted({chunk.filename for chunk in chunks})

    memory.save_message(conversation_id, "user", message)
    memory.save_message(conversation_id, "assistant", reply)
    return ChatResponse(
        conversation_id=conversation_id, answer=reply, intent=intent, sources=sources  # type: ignore[arg-type]
    )