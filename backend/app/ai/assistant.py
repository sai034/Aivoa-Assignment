"""Rule-based near-duplicate detection against saved complaints."""
from __future__ import annotations

from difflib import SequenceMatcher


def find_duplicates(existing: list, fields: dict | None, text: str) -> list[dict]:
    """Flag likely-duplicate saved complaints.

    Strong signal: same batch number. Secondary: same product + similar
    description. Returns hits sorted by similarity desc.
    """
    fields = fields or {}
    batch = (fields.get("batch_number") or "").strip().lower()
    product = (fields.get("product_name") or "").strip().lower()
    desc = (fields.get("complaint_description") or text or "").strip().lower()

    hits: list[dict] = []
    for c in existing:
        reasons: list[str] = []
        score = 0.0
        c_batch = (c.batch_number or "").strip().lower()
        c_product = (c.product_name or "").strip().lower()
        c_desc = (c.complaint_description or c.source_text or "").strip().lower()

        if batch and c_batch and batch == c_batch:
            score = max(score, 0.9)
            reasons.append(f"same batch {c.batch_number}")
        if product and c_product and product == c_product:
            score = max(score, score + 0.15 if score else 0.4)
            reasons.append("same product")
        if desc and c_desc:
            sim = SequenceMatcher(None, desc[:500], c_desc[:500]).ratio()
            if sim > 0.55:
                score = max(score, sim)
                reasons.append(f"{int(sim * 100)}% similar description")

        if score >= 0.55 and reasons:
            hits.append(
                {
                    "id": c.id,
                    "complaint_number": c.complaint_number,
                    "batch_number": c.batch_number,
                    "product_name": c.product_name,
                    "similarity": round(min(score, 0.99), 2),
                    "reason": "; ".join(reasons),
                }
            )
    hits.sort(key=lambda h: h["similarity"], reverse=True)
    return hits[:5]
