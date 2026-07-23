"""AIVOA Copilot — a stateful LangGraph agent driving the complaint workflow.

The graph routes each user turn by intent and acts accordingly:

                       ┌──► parse   (extract a new complaint + risk assessment)
    START ─► route ────┼──► update  (apply a conversational field correction)
                       └──► answer  (answer a question about the complaint)
                                     → END

Every node attempts a real Groq (`gemma2-9b-it`) call and gracefully falls
back to deterministic heuristics (`mock.py`) so the workflow is always
demonstrable. If `langgraph` is unavailable, a sequential fallback with the
same `.invoke()` contract keeps the API working.
"""
from __future__ import annotations

import json
from typing import Any, TypedDict

from . import mock, prompts
from .llm import LLMUnavailable, llm_complete, llm_json
from ..schemas import FIELD_KEYS


class CopilotState(TypedDict, total=False):
    message: str
    history: list[dict]
    current_fields: dict
    intent: str
    fields: dict
    changed_fields: list[str]
    reply: str
    ai_mode: str


def _clean_fields(raw: Any) -> dict:
    if not isinstance(raw, dict):
        return {}
    out = {}
    for key in FIELD_KEYS:
        if key in raw:
            val = raw[key]
            if isinstance(val, str):
                val = val.strip() or None
            out[key] = val
    return out


def _has_fields(fields: dict) -> bool:
    return any(v for v in (fields or {}).values())


def _format_history(history: list[dict]) -> str:
    return "\n".join(f"{m['role']}: {m['content']}" for m in (history or [])[-6:]) or "(none)"


# ── Router ──
def route_node(state: CopilotState) -> dict:
    message = state.get("message", "")
    has = _has_fields(state.get("current_fields", {}))
    try:
        raw = llm_json(
            prompts.ROUTE_SYSTEM,
            prompts.ROUTE_USER.format(
                state="populated" if has else "empty",
                history=_format_history(state.get("history", [])),
                message=message,
            ),
        )
        intent = raw.get("intent", "").lower()
        if intent not in {"parse", "update", "question"}:
            raise ValueError("bad intent")
        return {"intent": intent}
    except (LLMUnavailable, Exception):
        return {"intent": _heuristic_intent(message, has)}


def _heuristic_intent(message: str, has_fields: bool) -> str:
    low = message.lower().strip()
    first = low.split(" ")[0] if low else ""
    is_question = low.endswith("?") or first in {
        "what", "why", "how", "is", "are", "should", "can", "does", "which",
        "who", "when", "will",
    }
    correction_cues = (
        "sorry", "actually", "correction", "change", "update", "should be",
        "instead", "is now", "the batch", "the quantity", "the product",
        "the customer", "the strength", "the severity", "it should",
    )
    parse_cues = (
        "reported", "complaint", "batch", "log this", "please log",
        "manufacturing", "expiry", "defect",
    )
    if has_fields and any(c in low for c in correction_cues) and not low.startswith(
        ("what", "why", "how", "is ", "does")
    ):
        return "update"
    if has_fields and is_question:
        return "question"
    if any(c in low for c in parse_cues) or len(message) > 80:
        return "parse"
    return "question" if has_fields else "parse"


# ── Parse ──
def parse_node(state: CopilotState) -> dict:
    text = state.get("message", "")
    try:
        raw = llm_json(prompts.PARSE_SYSTEM, prompts.PARSE_USER.format(text=text[:6000]))
        fields = _clean_fields(raw)
        if not any(fields.get(k) for k in ("product_name", "batch_number", "customer_name")):
            raise ValueError("empty parse")
        mode = "groq"
    except (LLMUnavailable, Exception):
        fields = mock.mock_parse(text)
        mode = "mock"

    changed = [k for k in FIELD_KEYS if fields.get(k)]
    reply = _parse_reply(fields)
    return {"fields": fields, "changed_fields": changed, "reply": reply, "ai_mode": mode}


def _parse_reply(fields: dict) -> str:
    product = fields.get("product_name") or "the reported product"
    cat = (fields.get("complaint_category") or "issue").lower()
    missing = [k.replace("_", " ") for k in ("batch_number", "affected_quantity", "expiry_date")
               if not fields.get(k)]
    note = f" Note: {', '.join(missing)} not provided." if missing else ""
    return (
        "Complaint parsed successfully. I've extracted the product details, mapped "
        f"the batch information, and generated an initial risk assessment for the "
        f"{cat} concerning {product}. Form populated on the left.{note}"
    )


# ── Update ──
def update_node(state: CopilotState) -> dict:
    message = state.get("message", "")
    current = dict(state.get("current_fields", {}))
    try:
        raw = llm_json(
            prompts.UPDATE_SYSTEM,
            prompts.UPDATE_USER.format(fields=json.dumps(current), message=message),
        )
        changes = _clean_fields(raw.get("changes", {}))
        changes = {k: v for k, v in changes.items() if v}
        if not changes:
            raise ValueError("no changes")
        mode = "groq"
    except (LLMUnavailable, Exception):
        changes = mock.mock_update(current, message)
        mode = "mock"

    merged = {**current, **changes}
    changed = list(changes.keys())
    reply = _update_reply(changes)
    return {"fields": merged, "changed_fields": changed, "reply": reply, "ai_mode": mode}


def _update_reply(changes: dict) -> str:
    if not changes:
        return (
            "I couldn't identify a specific field to update from that. Try e.g. "
            "\"the batch number is BMX240602 and the affected quantity is 48 capsules\"."
        )
    parts = [f'{k.replace("_", " ").title()} to "{v}"' for k, v in changes.items()]
    joined = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + f" and the {parts[-1]}"
    return f"Got it. I have updated the {joined} in the form."


# ── Answer ──
def answer_node(state: CopilotState) -> dict:
    message = state.get("message", "")
    current = state.get("current_fields", {})
    try:
        reply = llm_complete(
            prompts.ANSWER_SYSTEM,
            prompts.ANSWER_USER.format(
                fields=json.dumps(current),
                history=_format_history(state.get("history", [])),
                message=message,
            ),
        ).strip()
        if not reply:
            raise ValueError("empty")
        mode = "groq"
    except (LLMUnavailable, Exception):
        reply = mock.mock_answer(message, current)
        mode = "mock"
    return {"fields": current, "changed_fields": [], "reply": reply, "ai_mode": mode}


_ROUTES = {"parse": parse_node, "update": update_node, "question": answer_node}


# ── Graph construction ──
def _build_langgraph():
    from langgraph.graph import END, START, StateGraph

    graph = StateGraph(CopilotState)
    graph.add_node("route", route_node)
    graph.add_node("parse", parse_node)
    graph.add_node("update", update_node)
    graph.add_node("answer", answer_node)
    graph.add_edge(START, "route")
    graph.add_conditional_edges(
        "route",
        lambda s: s.get("intent", "parse"),
        {"parse": "parse", "update": "update", "question": "answer"},
    )
    for node in ("parse", "update", "answer"):
        graph.add_edge(node, END)
    return graph.compile()


class _SequentialFallback:
    """Mimics a compiled LangGraph's ``.invoke`` if langgraph is unavailable."""

    def invoke(self, state: dict) -> dict:
        merged = dict(state)
        merged.update(route_node(merged))
        merged.update(_ROUTES[merged.get("intent", "parse")](merged))
        return merged


try:
    _COMPILED = _build_langgraph()
    GRAPH_BACKEND = "langgraph"
except Exception:  # pragma: no cover
    _COMPILED = _SequentialFallback()
    GRAPH_BACKEND = "sequential-fallback"


def run_copilot(message: str, current_fields: dict, history: list[dict]) -> CopilotState:
    """Run one Copilot turn over the current form + conversation."""
    result: CopilotState = _COMPILED.invoke(
        {"message": message, "current_fields": current_fields or {}, "history": history or []}
    )
    result.setdefault("ai_mode", "mock")
    result.setdefault("fields", current_fields or {})
    result.setdefault("changed_fields", [])
    return result
