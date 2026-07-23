"""AIVOA Copilot endpoints: chat-first parse / update / question + file upload."""
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Complaint
from ..schemas import (
    ComplaintBase,
    CopilotRequest,
    CopilotResponse,
    DuplicateHit,
)
from ..ai import assistant
from ..ai.document_parser import parse_document
from ..ai.graph import GRAPH_BACKEND, run_copilot

router = APIRouter(prefix="/api/ai", tags=["copilot"])

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB


def _turn(message: str, fields: dict, history: list[dict], db: Session) -> CopilotResponse:
    state = run_copilot(message, fields, history)
    result_fields = state.get("fields", {})
    duplicates: list[DuplicateHit] = []
    status = "Pending Triage"

    if state.get("intent") in {"parse", "update"}:
        status = "Ready to Commit"
        existing = list(db.scalars(select(Complaint)).all())
        duplicates = [
            DuplicateHit(**d)
            for d in assistant.find_duplicates(existing, result_fields, message)
        ]

    return CopilotResponse(
        reply=state.get("reply", ""),
        intent=state.get("intent", "question"),
        fields=ComplaintBase(**{k: result_fields.get(k) for k in ComplaintBase.model_fields}),
        changed_fields=state.get("changed_fields", []),
        status=status,
        duplicates=duplicates,
        ai_mode=state.get("ai_mode", "mock"),
    )


@router.get("/status")
def ai_status() -> dict:
    from ..config import settings

    return {
        "ai_mode": "groq" if settings.ai_enabled else "mock",
        "model": settings.groq_model,
        "graph_backend": GRAPH_BACKEND,
    }


@router.post("/copilot", response_model=CopilotResponse)
def copilot(payload: CopilotRequest, db: Session = Depends(get_db)) -> CopilotResponse:
    if not payload.message.strip():
        raise HTTPException(400, "Empty message")
    history = [m.model_dump() for m in payload.history]
    return _turn(payload.message, payload.fields.model_dump(), history, db)


@router.post("/copilot-file", response_model=CopilotResponse)
async def copilot_file(
    file: UploadFile = File(...),
    fields: str = Form("{}"),
    db: Session = Depends(get_db),
) -> CopilotResponse:
    import json

    data = await file.read()
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(413, "File exceeds 10 MB limit")
    text = parse_document(file.filename or "upload.txt", data)
    if not text.strip():
        raise HTTPException(
            422,
            "Could not extract text from the document (scanned images need OCR, "
            "which is out of scope). Try pasting the complaint text instead.",
        )
    try:
        current = json.loads(fields) or {}
    except json.JSONDecodeError:
        current = {}
    # A fresh document is always a parse; prefix so the router is unambiguous.
    return _turn(f"Please log this complaint:\n{text}", current, [], db)
