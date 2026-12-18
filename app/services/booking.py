# Interview booking: the LLM extracts details, code validates them and saves.

import re
from datetime import date, datetime
from typing import Any

from email_validator import validate_email, EmailNotValidError

from sqlalchemy.orm import Session

from app.db.models import Booking
from app.services import llm

SLOTS = ("name", "email", "booking_date", "booking_time")
EMAIL_RE = re.compile(r"[^\s<>@]+@[^\s<>]+")
BOOKING_WORDS = ("book", "schedule", "appointment")
CANCEL_WORDS = ("cancel", "never mind", "nevermind", "stop booking")
DATE_HINT = re.compile(
    r"\d|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|next",
    re.IGNORECASE,
)

NAME_RE = re.compile(
    r"(?:my name is|name is|this is|call me)\s+([A-Za-z][A-Za-z'\-]*(?:\s+[A-Za-z][A-Za-z'\-]*){0,3})",
    re.IGNORECASE,
)
BARE_NAME_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*(?:\s+[A-Za-z][A-Za-z'\-]*){0,3}")
STOP_WORDS = {"and", "my", "email", "at", "on", "for", "with", "the", "i"}

QUESTIONS = {
    "name": "Happy to book an interview. What is your full name?",
    "email": "Thanks! What is your email address?",
    "booking_date": "Which date would you like? (for example 2026-12-28)",
    "booking_time": "What time works for you? (for example 14:30)",
}


def wants_booking(message: str) -> bool:
    return any(word in message.lower() for word in BOOKING_WORDS)


def wants_cancel(message: str) -> bool:
    return any(word in message.lower() for word in CANCEL_WORDS)


def next_missing(state: dict[str, Any]) -> str | None:
    # Return the first booking field we still need, or None when all four are collected.
    for slot in SLOTS:
        if slot not in state:
            return slot
    return None


def _ask_llm(message: str, asking_for: str | None) -> dict[str, Any]:
    prompt = (
        f"Today is {date.today().isoformat()}. Extract interview booking details from the "
        "user message. Return JSON with keys: name, booking_date (YYYY-MM-DD), "
        "booking_time (24-hour HH:MM). Use null for anything the user did not say. "
        "Never guess or invent values.\n"
        f"The assistant just asked the user for: {asking_for or 'nothing'}.\n\n"
        f"User message: {message}"
    )
    return llm.chat_json([{"role": "user", "content": prompt}])


def _name_from_regex(message: str) -> str | None:
    # Find "my name is Ada Lovelace" and stop before words like "and" or "my".
    match = NAME_RE.search(message)
    if not match:
        return None
    words: list[str] = []
    for word in match.group(1).split():
        if word.lower() in STOP_WORDS:
            break
        words.append(word)
    return " ".join(words) or None


def update_state(state: dict[str, Any], message: str) -> dict[str, Any]:
    # Merge any valid details found in the message into the booking state.
    updated = dict(state)
    extracted = _ask_llm(message, next_missing(state))

    # Validate email format before adding it to booking state.
    if "email" not in updated and (match := EMAIL_RE.search(message)):
        try:
            valid_email = validate_email(
                match.group(0),
                check_deliverability=False,
            )
            updated["email"] = valid_email.normalized
        except EmailNotValidError:
            pass

    # Name: regex first, then a bare reply to "what is your name?", then the LLM.
        # Name extraction
    if "name" not in updated:
        name = _name_from_regex(message)

        if name is None and next_missing(updated) == "name":
            if not wants_booking(message) and "@" not in message:
                if BARE_NAME_RE.fullmatch(message.strip()):
                    name = message.strip()

        if name is None:
            candidate = extracted.get("name")
            if (
                isinstance(candidate, str)
                and "@" not in candidate
                and BARE_NAME_RE.fullmatch(candidate.strip())
                and candidate.strip().lower() in message.lower()
            ):
                name = candidate.strip()

        if name:
            updated["name"] = name

    # Dates and times must be valid, and the message must hint at them.
    booking_date = extracted.get("booking_date")
    if "booking_date" not in updated and isinstance(booking_date, str) and DATE_HINT.search(message):
        try:
            if date.fromisoformat(booking_date) >= date.today():
                updated["booking_date"] = booking_date
        except ValueError:
            pass

    booking_time = extracted.get("booking_time")
    if "booking_time" not in updated and isinstance(booking_time, str) and re.search(r"\d", message):
        try:
            updated["booking_time"] = datetime.strptime(booking_time, "%H:%M").strftime("%H:%M")
        except ValueError:
            pass

    return updated

def save_booking(db: Session, conversation_id: str, state: dict[str, Any]) -> Booking:
    fields: dict[str, Any] = {
        "name": state["name"],
        "email": state["email"],
        "booking_date": date.fromisoformat(state["booking_date"]),
        "booking_time": datetime.strptime(state["booking_time"], "%H:%M").time(),
    }
    if hasattr(Booking, "conversation_id"):  # present if you added that optional column
        fields["conversation_id"] = conversation_id

    booking = Booking(**fields)
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking