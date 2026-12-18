# Tests for the booking flow. The LLM is replaced by a fake, so no Ollama is needed.

from datetime import date

import pytest

from app.services import booking


def fake_llm(monkeypatch: pytest.MonkeyPatch, extracted: dict) -> None:
    # Make the "LLM" return exactly what we choose.
    monkeypatch.setattr(booking, "_ask_llm", lambda message, asking_for: extracted)


def test_name_and_email_found_even_if_llm_returns_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_llm(monkeypatch, {})
    state = booking.update_state(
        {}, "Book an interview, my name is Ada Lovelace and my email is ada@example.com"
    )
    assert state["name"] == "Ada Lovelace"
    assert state["email"] == "ada@example.com"


def test_invented_name_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    # The model returns a name the user never typed.
    fake_llm(monkeypatch, {"name": "Bob Smith"})
    state = booking.update_state({}, "I want a slot tomorrow at 3")
    assert "name" not in state


def test_past_date_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_llm(monkeypatch, {"booking_date": "2020-01-01"})
    state = booking.update_state({}, "on 2020-01-01")
    assert "booking_date" not in state


def test_future_date_is_accepted(monkeypatch: pytest.MonkeyPatch) -> None:
    future = date(date.today().year + 1, 6, 15).isoformat()
    fake_llm(monkeypatch, {"booking_date": future})
    state = booking.update_state({}, future)
    assert state["booking_date"] == future


def test_invalid_time_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_llm(monkeypatch, {"booking_time": "25:99"})
    state = booking.update_state({}, "at 25:99")
    assert "booking_time" not in state


def test_bare_reply_is_accepted_as_name_when_asked(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_llm(monkeypatch, {})
    state = booking.update_state({"active": True}, "Ada Lovelace")
    assert state["name"] == "Ada Lovelace"


def test_booking_request_is_not_saved_as_a_name(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_llm(monkeypatch, {})
    state = booking.update_state({"active": True}, "I want to book an interview")
    assert "name" not in state


def test_fields_are_requested_in_order() -> None:
    assert booking.next_missing({}) == "name"
    assert booking.next_missing({"name": "Ada"}) == "email"
    assert booking.next_missing({"name": "Ada", "email": "a@b.co"}) == "booking_date"
    full = {"name": "Ada", "email": "a@b.co", "booking_date": "2030-01-01", "booking_time": "10:00"}
    assert booking.next_missing(full) is None