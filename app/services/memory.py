# Redis-based conversational memory and booking state.

import json
from typing import Any

import redis

from app.config import settings

MAX_MESSAGES = 20  # keep only the most recent messages
TTL_SECONDS = 86400  # conversations expire after 24 hours

redis_client = redis.Redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
)


def _history_key(conversation_id: str) -> str:
    return f"chat:{conversation_id}:history"


def _booking_key(conversation_id: str) -> str:
    return f"chat:{conversation_id}:booking"


def check_redis_connection() -> bool:
    # Check whether Redis is available.
    return bool(redis_client.ping())


def get_chat_history(conversation_id: str) -> list[dict[str, str]]:
    # Retrieve conversation history from Redis, oldest message first.
    messages = redis_client.lrange(_history_key(conversation_id), 0, -1)
    return [json.loads(message) for message in messages]


def save_message(conversation_id: str, role: str, content: str) -> None:
    # Save a message, keep only the latest MAX_MESSAGES, and refresh the expiry.
    key = _history_key(conversation_id)
    message = {"role": role, "content": content}

    redis_client.rpush(key, json.dumps(message))
    redis_client.ltrim(key, -MAX_MESSAGES, -1)
    redis_client.expire(key, TTL_SECONDS)


def get_booking_state(conversation_id: str) -> dict[str, Any]:
    # Return the booking details collected so far (empty dict if none).
    raw = redis_client.get(_booking_key(conversation_id))
    return json.loads(raw) if raw else {}


def set_booking_state(conversation_id: str, state: dict[str, Any]) -> None:
    # Store the booking details collected so far.
    redis_client.set(_booking_key(conversation_id), json.dumps(state), ex=TTL_SECONDS)


def clear_booking_state(conversation_id: str) -> None:
    # Forget any booking in progress.
    redis_client.delete(_booking_key(conversation_id))


def clear_conversation(conversation_id: str) -> None:
    # Delete both the history and any booking in progress.
    redis_client.delete(
        _history_key(conversation_id),
        _booking_key(conversation_id),
    )