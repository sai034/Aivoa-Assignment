"""Groq LLM access + robust JSON helpers.

Everything here is defensive: if `langchain-groq` isn't installed, no key is
configured, or a call fails at runtime, the caller falls back to the
deterministic mock so the workflow is always demonstrable.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from typing import Any

from ..config import settings


class LLMUnavailable(RuntimeError):
    """Raised when a real Groq call cannot be made."""


@lru_cache
def _client():
    if not settings.ai_enabled:
        raise LLMUnavailable("GROQ_API_KEY not configured")
    try:
        from langchain_groq import ChatGroq
    except ImportError as exc:  # pragma: no cover
        raise LLMUnavailable("langchain-groq not installed") from exc

    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0.1,
        max_retries=1,
        timeout=30,
    )


def llm_complete(system: str, user: str, temperature: float | None = None) -> str:
    """Return raw assistant text for a system+user prompt."""
    client = _client()
    if temperature is not None:
        client = client.bind(temperature=temperature)
    resp = client.invoke(
        [("system", system), ("human", user)]
    )
    return resp.content if isinstance(resp.content, str) else str(resp.content)


def _extract_json(text: str) -> Any:
    """Pull the first JSON object/array out of a possibly-noisy LLM reply."""
    text = text.strip()
    # Strip ```json fences
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Fall back to first balanced {...} or [...]
    match = re.search(r"(\{.*\}|\[.*\])", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    raise ValueError("No JSON found in LLM response")


def llm_json(system: str, user: str) -> Any:
    """Call the LLM and parse its reply as JSON."""
    raw = llm_complete(system, user)
    return _extract_json(raw)
