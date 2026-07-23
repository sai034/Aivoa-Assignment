"""SQLAlchemy models for the Customer Complaint QMS module."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Complaint(Base):
    __tablename__ = "complaints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    complaint_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)

    # 1. Origin & customer details
    complaint_source: Mapped[str | None] = mapped_column(String(64))
    customer_name: Mapped[str | None] = mapped_column(String(255))

    # 2. Product & batch identification
    product_name: Mapped[str | None] = mapped_column(String(255))
    product_strength: Mapped[str | None] = mapped_column(String(128))
    batch_number: Mapped[str | None] = mapped_column(String(128))
    affected_quantity: Mapped[str | None] = mapped_column(String(128))
    manufacturing_date: Mapped[str | None] = mapped_column(String(64))
    expiry_date: Mapped[str | None] = mapped_column(String(64))

    # 3. Facility & material impact
    originating_site_block: Mapped[str | None] = mapped_column(String(255))
    impacted_npm: Mapped[str | None] = mapped_column(String(255))

    # 4. Defect analysis
    complaint_category: Mapped[str | None] = mapped_column(String(128))
    complaint_description: Mapped[str | None] = mapped_column(Text)

    # 5. AI copilot risk assessment
    severity: Mapped[str | None] = mapped_column(String(32))
    suggested_next_action: Mapped[str | None] = mapped_column(Text)
    initial_risk_assessment: Mapped[str | None] = mapped_column(Text)

    # Workflow
    status: Mapped[str] = mapped_column(String(32), default="Committed")

    # Raw source kept for traceability / duplicate detection
    source_text: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=_utcnow, onupdate=_utcnow
    )
