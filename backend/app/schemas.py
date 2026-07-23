"""Pydantic schemas (API contract) + controlled vocabularies.

The field set mirrors the AIVOA demo's QMS complaint record:
Origin & Customer · Product & Batch · Facility & Material Impact ·
Defect Analysis · AI Copilot Risk Assessment.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

# ── Controlled vocabularies (surfaced to the frontend dropdowns) ──
COMPLAINT_SOURCES = [
    "Email", "Phone Call", "Pharmacy", "Hospital", "Distributor",
    "Customer Portal", "Regulatory Agency", "Sales Representative",
]
COMPLAINT_CATEGORIES = [
    "Product Defect - Discoloration", "Foreign Matter Contamination",
    "Packaging Defect", "Labeling Error", "Out of Specification (OOS)",
    "Adverse Drug Reaction", "Broken / Damaged Product",
    "Microbial Contamination", "Tampering / Counterfeit",
]
SEVERITIES = ["Critical", "Major", "Minor"]
STATUSES = ["Pending Triage", "Ready to Commit", "Committed", "Under Investigation"]

# The complete list of AI-populatable form fields (single source of truth).
FIELD_KEYS = [
    "complaint_source", "customer_name",
    "product_name", "product_strength", "batch_number", "affected_quantity",
    "manufacturing_date", "expiry_date",
    "originating_site_block", "impacted_npm",
    "complaint_category", "complaint_description",
    "severity", "suggested_next_action", "initial_risk_assessment",
]


# ── Complaint field payloads ──
class ComplaintBase(BaseModel):
    # 1. Origin & customer details
    complaint_source: str | None = None
    customer_name: str | None = None
    # 2. Product & batch identification
    product_name: str | None = None
    product_strength: str | None = None
    batch_number: str | None = None
    affected_quantity: str | None = None
    manufacturing_date: str | None = None
    expiry_date: str | None = None
    # 3. Facility & material impact
    originating_site_block: str | None = None
    impacted_npm: str | None = None
    # 4. Defect analysis
    complaint_category: str | None = None
    complaint_description: str | None = None
    # 5. AI copilot risk assessment
    severity: str | None = None
    suggested_next_action: str | None = None
    initial_risk_assessment: str | None = None


class ComplaintCreate(ComplaintBase):
    status: str = "Committed"
    source_text: str | None = None


class ComplaintUpdate(ComplaintCreate):
    pass


class ComplaintOut(ComplaintCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    complaint_number: str
    created_at: datetime
    updated_at: datetime


# ── Copilot (chat-first agent) payloads ──
class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class CopilotRequest(BaseModel):
    message: str = Field(..., description="User message or pasted complaint text")
    fields: ComplaintBase = ComplaintBase()
    history: list[ChatMessage] = []


class DuplicateHit(BaseModel):
    id: int
    complaint_number: str
    batch_number: str | None = None
    product_name: str | None = None
    similarity: float
    reason: str


class CopilotResponse(BaseModel):
    reply: str
    intent: str  # "parse" | "update" | "question"
    fields: ComplaintBase
    changed_fields: list[str] = []
    status: str = "Pending Triage"
    duplicates: list[DuplicateHit] = []
    ai_mode: str  # "groq" | "mock"


class VocabularyOut(BaseModel):
    complaint_sources: list[str] = COMPLAINT_SOURCES
    complaint_categories: list[str] = COMPLAINT_CATEGORIES
    severities: list[str] = SEVERITIES
    statuses: list[str] = STATUSES
