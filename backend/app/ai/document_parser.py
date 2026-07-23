"""Extract plain text from uploaded complaint documents.

Supports PDF, DOCX, TXT and EML. Production-grade OCR is explicitly out of
scope per the assignment; scanned-image PDFs will simply yield little text.
"""
from __future__ import annotations

import io
from email import policy
from email.parser import BytesParser


def parse_document(filename: str, data: bytes) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return _parse_pdf(data)
    if name.endswith(".docx"):
        return _parse_docx(data)
    if name.endswith(".eml"):
        return _parse_eml(data)
    # txt / md / anything else → best-effort decode
    return data.decode("utf-8", errors="ignore")


def _parse_pdf(data: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        return ""
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages).strip()


def _parse_docx(data: bytes) -> str:
    try:
        import docx
    except ImportError:
        return ""
    document = docx.Document(io.BytesIO(data))
    return "\n".join(p.text for p in document.paragraphs).strip()


def _parse_eml(data: bytes) -> str:
    msg = BytesParser(policy=policy.default).parsebytes(data)
    header = f"From: {msg.get('from', '')}\nSubject: {msg.get('subject', '')}\n\n"
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                body += part.get_content()
    else:
        body = msg.get_content()
    return (header + body).strip()
