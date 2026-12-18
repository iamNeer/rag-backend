"""Chat LLM client. Works with Ollama, OpenAI, Groq or any OpenAI-compatible server."""
import json
from functools import lru_cache
from typing import Any

from openai import OpenAI

from app.config import settings

ChatMessage = dict[str, str]


@lru_cache
def _client() -> OpenAI:
    return OpenAI(base_url=settings.LLM_BASE_URL, api_key=settings.LLM_API_KEY)


def chat(messages: list[ChatMessage], temperature: float = 0.2) -> str:
    """Return the model's text reply."""
    response = _client().chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,  # type: ignore[arg-type]
        temperature=temperature,
    )
    return (response.choices[0].message.content or "").strip()


def chat_json(messages: list[ChatMessage]) -> dict[str, Any]:
    """Ask for a JSON object back; return {} if the model's output isn't valid JSON."""
    response = _client().chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,  # type: ignore[arg-type]
        temperature=0,
        response_format={"type": "json_object"},
    )
    try:
        parsed = json.loads(response.choices[0].message.content or "{}")
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}