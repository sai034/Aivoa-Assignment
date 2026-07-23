"""Deterministic, dependency-free heuristics used when no Groq key is present.

Keeps the ENTIRE AIVOA Copilot workflow (parse / conversational update /
question) demonstrable offline. Rule-based (regex + keyword maps), so behaviour
is predictable during a demo.
"""
from __future__ import annotations

import re

_DATE_RE = re.compile(
    r"\b(\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|"
    r"\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}|[A-Za-z]{3,9}\s+\d{4}|"
    r"[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})\b"
)

# category → (keywords, severity, next_action, risk_assessment)
_CATEGORY_RULES = [
    (
        "Foreign Matter Contamination",
        ["foreign", "particle", "black speck", "dark particle", "metal", "glass fragment", "insect", "fiber"],
        "Critical",
        "Laboratory investigation & manufacturing review",
        "Potential foreign matter contamination. High impact to API/product quality. "
        "Investigation of manufacturing and packaging controls required.",
    ),
    (
        "Microbial Contamination",
        ["microbial", "mold", "mould", "fungus", "bacterial", "sterility"],
        "Critical",
        "Quarantine batch & initiate sterility investigation",
        "Possible microbial contamination with potential patient-safety impact; "
        "quarantine and investigate environmental monitoring data.",
    ),
    (
        "Adverse Drug Reaction",
        ["adverse", "allergic reaction", "hospitalis", "hospitaliz", "anaphyla", "side effect"],
        "Critical",
        "Escalate to Pharmacovigilance & QA immediately",
        "Reported adverse reaction — potential patient-safety signal. Escalate to "
        "pharmacovigilance and assess batch disposition.",
    ),
    (
        "Product Defect - Discoloration",
        ["discolor", "discolour", "colour change", "color change", "faded", "spots"],
        "Major",
        "Route to QA Investigation & Issue Replacement",
        "Potential moisture ingress or primary packaging seal failure leading to "
        "discoloration. Requires investigation and retained-sample testing.",
    ),
    (
        "Labeling Error",
        ["label", "mislabel", "misprint", "artwork", "wrong strength"],
        "Major",
        "Route to QA & Packaging for artwork verification",
        "Labeling/artwork discrepancy that may affect dosing accuracy; verify "
        "against approved artwork and assess batch scope.",
    ),
    (
        "Broken / Damaged Product",
        ["broken", "cracked", "leaking", "crushed", "shattered", "damaged"],
        "Major",
        "Route to QA Investigation & Issue Replacement",
        "Physical damage likely from packaging or transit; assess batch and "
        "transit conditions, issue replacement as required.",
    ),
    (
        "Packaging Defect",
        ["packaging", "seal", "blister", "cap", "carton"],
        "Major",
        "Route to QA & Packaging Investigation",
        "Primary/secondary packaging defect; evaluate line-clearance and "
        "in-process packaging controls.",
    ),
    (
        "Out of Specification (OOS)",
        ["out of specification", "oos", "assay", "dissolution", "impurit"],
        "Critical",
        "Initiate OOS investigation per SOP",
        "Out-of-specification result requires a formal OOS investigation and "
        "assessment of impacted batches.",
    ),
]

_SOURCE_KEYWORDS = {
    "Pharmacy": ["pharmacy"],
    "Hospital": ["hospital"],
    "Distributor": ["distributor", "wholesaler"],
    "Regulatory Agency": ["fda", "regulatory", "cdsco", "ema", "field alert"],
    "Phone Call": ["called", "over the phone", "over the call", "phone complaint"],
    "Customer Portal": ["portal", "ticket", "case id"],
    "Email": ["from:", "subject:", "wrote:", "@", "email"],
}


def _search(patterns: list[str], text: str, flags: int = re.IGNORECASE) -> str | None:
    for pat in patterns:
        m = re.search(pat, text, flags)
        if m:
            return (m.group(1) if m.groups() else m.group(0)).strip(" .,:;-")
    return None


def _detect_category(text: str):
    low = text.lower()
    for name, kws, sev, action, risk in _CATEGORY_RULES:
        for kw in kws:
            idx = low.find(kw)
            if idx != -1 and not _is_negated(low, idx):
                return name, sev, action, risk
    return (
        "Product Quality Complaint",
        "Major",
        "Route to QA Investigation",
        "Quality complaint requiring standard investigation to determine root cause "
        "and batch impact.",
    )


def _is_negated(low: str, idx: int) -> bool:
    return any(neg in low[max(0, idx - 12): idx] for neg in ("no ", "not ", "without ", "n't "))


def _source(text: str) -> str:
    low = text.lower()
    for label, kws in _SOURCE_KEYWORDS.items():
        if any(kw in low for kw in kws):
            return label
    return "Email"


# ── Parse: full extraction + risk assessment ──
def mock_parse(text: str) -> dict:
    t = text or ""
    category, severity, next_action, risk = _detect_category(t)

    customer = _search(
        [
            # Highest priority: an explicit complainant/customer label.
            r"(?i:complainant|customer name|on behalf of)[:\s]+([A-Z][A-Za-z.&'\- ]{2,50}?"
            r"(?:Pharmacy|Healthcare|Hospital|Formulations|Limited|Laboratories|"
            r"Labs|Life Sciences|Pharma|Ltd|Inc|LLC|Clinic|Group))",
            r"^([A-Z][A-Za-z.&'\- ]{2,40}?)\s+reported\b",
            r"\b([A-Z][A-Za-z.&'\- ]{2,45}?(?:Pharmacy|Hospital|Formulations|"
            r"Life Sciences|Laboratories|Labs|Limited|Ltd|Inc|LLC|Clinic))\b",
        ],
        t,
        flags=0,
    )

    product = _search(
        [
            r"(?i:product|medicine|drug)[:\s]+([A-Z][^\n,.;]{2,48})",
            r"\b([A-Z][a-z]{3,}(?:\s+[A-Z][a-z]+)?\s+"
            r"(?:API|Capsules?|Tablets?|Injection|Syrup|Suspension|Solution|"
            r"Cream|Ointment|Gel|Drops))\b",
            r"\b([A-Z][a-z]+(?:cin|zole|pril|olol|statin|mycin|dine|pam|formin))\b",
        ],
        t,
        flags=0,
    )

    strength = _search(
        [
            r"\b(\d+\s?(?:mg|mcg|g|ml|%|IU)(?:\s?/\s?\d+\s?ml)?)\b",
            r"\b(IP/BP|IP|BP|USP|EP)\b",
        ],
        t,
    )

    batch = _search(
        [
            r"(?:batch|lot)\s*(?:number|no\.?|/?\s*lot)?[:\s#]*([A-Z0-9][A-Z0-9\- ]{3,20})",
            r"\bB\.?No\.?[:\s#]*([A-Z0-9][A-Z0-9\-]{3,20})",
        ],
        t,
    )

    quantity = _search(
        [
            r"\b(\d[\d,]*\s?(?:kg|g|units?|tablets?|capsules?|bottles?|vials?|"
            r"strips?|boxes?|packs?|drums?)(?:\s*\([^)]*\))?)",
        ],
        t,
    )

    # Don't let the product name swallow the strength (e.g. "... API IP/BP").
    if product and strength and strength.lower() in product.lower():
        product = re.sub(re.escape(strength), "", product, flags=re.IGNORECASE).strip(" -/")

    mfg = _search(
        [r"(?:mfg|manufactur\w*|mfd)\.?\s*(?:date)?[:\s]*" + _DATE_RE.pattern], t
    )
    exp = _search(
        [r"(?:exp\w*|expiry|use by|best before)\.?\s*(?:date)?[:\s]*" + _DATE_RE.pattern],
        t,
    )

    return {
        "complaint_source": _source(t),
        "customer_name": customer,
        "product_name": product,
        "product_strength": strength,
        "batch_number": batch,
        "affected_quantity": quantity,
        "manufacturing_date": mfg,
        "expiry_date": exp,
        "originating_site_block": _search(
            [r"(?i:site|block|plant|facility)[:\s]+([A-Z0-9][A-Za-z0-9\- ]{1,30})"],
            t,
            flags=0,
        ),
        "impacted_npm": _search(
            [r"(?i:packaging|npm|container|drum|blister|carton)[:\s]+([A-Za-z0-9][^\n.;]{2,40})"],
            t,
        ),
        "complaint_category": category,
        "complaint_description": _describe(t, customer, quantity, category),
        "severity": severity,
        "suggested_next_action": next_action,
        "initial_risk_assessment": risk,
    }


def _describe(text: str, customer: str | None, quantity: str | None, category: str) -> str:
    who = customer or "The customer"
    issue = category.split(" - ")[-1].lower() if " - " in category else category.lower()
    qty = f"{quantity} affected — " if quantity else ""
    # Try to reuse the customer's own words for the core sentence.
    body = re.sub(r"(?im)^(from|to|subject|date|sent|cc):.*$", "", text)
    body = re.sub(r"please log this complaint\.?", "", body, flags=re.IGNORECASE)
    body = re.sub(r"\s+", " ", body).strip()
    first = re.split(r"(?<=[.!?])\s+", body)[0] if body else ""
    if len(first) > 20:
        return (f"{qty}{first}".strip())[:400]
    return f"{who} reported a {issue}. Requesting investigation and replacement."[:400]


# ── Update: apply a correction ──
_FIELD_PATTERNS = {
    "batch_number": r"(?:batch|lot)\s*(?:number|no\.?|/?\s*lot)?\s*(?:is|to|=|:)?\s*"
    r"([A-Z0-9][A-Z0-9\- ]{2,20}?)(?=\s+and\b|[,.]|$)",
    "affected_quantity": r"(?:affected\s+)?(?:quantity|qty)\s*(?:is|to|=|:)?\s*"
    r"(\d[\d,]*\s?[A-Za-z]+(?:\s*\([^)]*\))?)",
    "product_name": r"product\s*(?:name)?\s*(?:is|to|=|:)\s*([A-Za-z][^,.;]{2,48})",
    "product_strength": r"(?:strength|grade)\s*(?:is|to|=|:)\s*([A-Za-z0-9][^,.;]{1,20})",
    "customer_name": r"customer\s*(?:name)?\s*(?:is|to|=|:)\s*([A-Z][^,.;]{2,48})",
    "manufacturing_date": r"(?:mfg|manufactur\w*)\s*(?:date)?\s*(?:is|to|=|:)\s*"
    + _DATE_RE.pattern,
    "expiry_date": r"(?:exp\w*|expiry)\s*(?:date)?\s*(?:is|to|=|:)\s*" + _DATE_RE.pattern,
    "severity": r"severity\s*(?:is|to|=|:)\s*(Critical|Major|Minor)",
    "complaint_category": r"category\s*(?:is|to|=|:)\s*([A-Za-z][^,.;]{2,48})",
}


def mock_update(fields: dict, message: str) -> dict:
    changes: dict[str, str] = {}
    for key, pattern in _FIELD_PATTERNS.items():
        val = _search([pattern], message)
        if val:
            changes[key] = val.strip(" .,:;-")
    return changes


# ── Question ──
def mock_answer(message: str, fields: dict) -> str:
    f = fields or {}
    low = message.lower()
    if any(w in low for w in ("risk", "severity", "critical", "priority")):
        sev = f.get("severity") or "not yet assessed"
        return (
            f"Assessed severity is {sev}. {f.get('initial_risk_assessment') or ''} "
            "Suggested next action: "
            f"{f.get('suggested_next_action') or 'route to QA investigation'}. "
            "(AI responses may contain errors — please verify.)"
        )
    if any(w in low for w in ("missing", "complete", "incomplete", "need")):
        missing = [k.replace("_", " ") for k in
                   ("product_name", "batch_number", "complaint_category", "complaint_description")
                   if not f.get(k)]
        if missing:
            return (
                "Before committing, please capture: " + ", ".join(missing) + ". "
                "(AI responses may contain errors — please verify.)"
            )
        return "The record has the critical fields captured and looks ready to commit."
    known = ", ".join(f"{k.replace('_',' ')}: {v}" for k, v in f.items() if v) or "no fields yet"
    return (
        "Here's what I have for this complaint — " + known + ". "
        "You can paste a complaint to parse it, correct any field, or ask about the "
        "risk assessment. (AI responses may contain errors — please verify.)"
    )
