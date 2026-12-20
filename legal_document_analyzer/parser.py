"""Structural parser: splits raw text into titled clauses/sections."""
import re

from .exceptions import EmptyDocumentError, DocumentTooLargeError
from .models import Clause, Document
from .utils import normalize_whitespace, document_id

_HEADING_PATTERNS = [
    re.compile(r"^(?:ARTICLE|Article)\s+([IVXLCDM\d]+)[\s.:-]*(.*)$"),
    re.compile(r"^(?:SECTION|Section)\s+(\d+(?:\.\d+)*)[\s.:-]*(.*)$"),
    re.compile(r"^(\d+(?:\.\d+)*)[.)]\s+([A-Z][A-Za-z ,&'/\-]{2,80})$"),
    re.compile(r"^([A-Z][A-Z ,&'/\-]{3,80})$"),  # ALL-CAPS heading line
    re.compile(r"^#{1,6}\s+(.+)$"),  # markdown heading
]


def _heading_of(line):
    line = line.strip()
    if not line or len(line) > 110:
        return None
    for pat in _HEADING_PATTERNS:
        m = pat.match(line)
        if m:
            title = (m.group(m.lastindex) or "").strip(" .:-")
            # ALL-CAPS pattern: whole line is the title, but a full sentence
            # in caps ending with a period is body text, not a heading.
            if pat is _HEADING_PATTERNS[3] and (line.endswith(".") or len(line.split()) > 9):
                return None
            return title.title() if title.isupper() else (title or line)
    return None


def infer_title(text, fallback="Untitled Document"):
    for line in (text or "").splitlines():
        line = line.strip().lstrip("#").strip()
        if line:
            return line[:120]
    return fallback


def parse_document(text, title="", source="", max_chars=2_000_000):
    if text is None or not str(text).strip():
        raise EmptyDocumentError("document text is empty")
    if len(text) > max_chars:
        raise DocumentTooLargeError(f"document has {len(text)} chars, limit is {max_chars}")
    clean = normalize_whitespace(str(text))
    doc_title = title.strip() if title and title.strip() else infer_title(clean)
    return Document(title=doc_title, text=clean,
                    doc_id=document_id(clean, doc_title), source=source or "")


def split_clauses(document):
    """Split a Document into Clauses using headings; fall back to paragraphs."""
    lines = document.text.split("\n")
    sections = []  # (heading, [lines])
    current_heading, current = "Preamble", []
    seen_heading = False
    for line in lines:
        heading = _heading_of(line)
        if heading is not None:
            if current and any(l.strip() for l in current):
                sections.append((current_heading, current))
            elif seen_heading:
                sections.append((current_heading, current))
            current_heading, current, seen_heading = heading, [], True
        else:
            current.append(line)
    if current and any(l.strip() for l in current):
        sections.append((current_heading, current))
    if not seen_heading:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", document.text) if p.strip()]
        sections = [(f"Paragraph {i + 1}", [p]) for i, p in enumerate(paragraphs)]
    clauses = []
    for heading, body_lines in sections:
        body = normalize_whitespace("\n".join(body_lines))
        if not body and heading == "Preamble":
            continue
        clauses.append(Clause(index=len(clauses), heading=heading, text=body))
    if not clauses:
        clauses = [Clause(index=0, heading="Document", text=document.text)]
    return clauses
