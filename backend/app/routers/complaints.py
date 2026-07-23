"""CRUD endpoints for customer complaints + controlled vocabularies."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Complaint
from ..schemas import (
    ComplaintCreate,
    ComplaintOut,
    ComplaintUpdate,
    VocabularyOut,
)

router = APIRouter(prefix="/api", tags=["complaints"])


def _next_number(db: Session) -> str:
    year = datetime.now(timezone.utc).year
    count = db.scalar(select(func.count()).select_from(Complaint)) or 0
    return f"CMP-{year}-{count + 1:04d}"


@router.get("/vocabulary", response_model=VocabularyOut)
def get_vocabulary() -> VocabularyOut:
    return VocabularyOut()


@router.get("/complaints", response_model=list[ComplaintOut])
def list_complaints(db: Session = Depends(get_db)) -> list[Complaint]:
    return list(
        db.scalars(select(Complaint).order_by(Complaint.created_at.desc())).all()
    )


@router.get("/complaints/{complaint_id}", response_model=ComplaintOut)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)) -> Complaint:
    obj = db.get(Complaint, complaint_id)
    if not obj:
        raise HTTPException(404, "Complaint not found")
    return obj


@router.post("/complaints", response_model=ComplaintOut, status_code=201)
def create_complaint(
    payload: ComplaintCreate, db: Session = Depends(get_db)
) -> Complaint:
    obj = Complaint(**payload.model_dump(), complaint_number=_next_number(db))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/complaints/{complaint_id}", response_model=ComplaintOut)
def update_complaint(
    complaint_id: int, payload: ComplaintUpdate, db: Session = Depends(get_db)
) -> Complaint:
    obj = db.get(Complaint, complaint_id)
    if not obj:
        raise HTTPException(404, "Complaint not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/complaints/{complaint_id}", status_code=204)
def delete_complaint(complaint_id: int, db: Session = Depends(get_db)) -> None:
    obj = db.get(Complaint, complaint_id)
    if not obj:
        raise HTTPException(404, "Complaint not found")
    db.delete(obj)
    db.commit()
