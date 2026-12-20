"""Entity extraction: dates, money, percents, contacts, parties, defined terms."""
import re

from .models import Entity

_MONTHS = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"])}
_MONTH_ALT = "|".join(m.capitalize() for m in _MONTHS)

_PATTERNS = [
    ("date", re.compile(rf"\b({_MONTH_ALT})\s+(\d{{1,2}})(?:st|nd|rd|th)?,\s*(\d{{4}})\b")),
    ("date", re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")),
    ("date", re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")),
    ("money", re.compile(r"[$€£]\s?\d[\d,]*(?:\.\d{2})?\b")),
    ("money", re.compile(r"\b\d[\d,]*(?:\.\d{2})?\s?(?:USD|EUR|GBP|dollars|euros|pounds)\b", re.I)),
    ("percent", re.compile(r"\b\d+(?:\.\d+)?\s?%")),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("url", re.compile(r"https?://[^\s)]+")),
    ("duration", re.compile(r"\b\d+\s?(?:days?|weeks?|months?|years?)\b", re.I)),
    ("party", re.compile(r"\b([A-Z][A-Za-z&'.\-]+(?:\s+[A-Z][A-Za-z&'.\-]+){0,4}\s+"
                         r"(?:LLC|Inc\.?|Ltd\.?|Corp\.?|Corporation|Company|GmbH|LLP|LP|PLC))\b")),
    ("defined_term", re.compile(r'\(\s*"?([A-Z][A-Za-z ]{1,40}?)"?\s*\)')),
    ("defined_term", re.compile(r'"([A-Z][A-Za-z ]{1,40}?)"\s+(?:means|shall mean)')),
]


def _normalize(kind, value, match):
    if kind == "date" and match.lastindex == 3:
        g = match.groups()
        if g[0].lower() in _MONTHS:
            return f"{int(g[2]):04d}-{_MONTHS[g[0].lower()]:02d}-{int(g[1]):02d}"
        if len(g[0]) == 4:  # ISO
            return f"{g[0]}-{g[1]}-{g[2]}"
        return f"{int(g[2]):04d}-{int(g[0]):02d}-{int(g[1]):02d}"
    if kind == "money":
        digits = re.sub(r"[^\d.]", "", value)
        return digits
    return value.strip()


def extract_entities(text):
    entities, seen_spans = [], []
    for kind, pattern in _PATTERNS:
        for m in pattern.finditer(text or ""):
            if any(m.start() < e and s < m.end() for s, e in seen_spans if kind == "date"):
                continue
            value = m.group(1) if kind in ("party", "defined_term") else m.group()
            entities.append(Entity(kind=kind, value=value.strip(), start=m.start(),
                                   end=m.end(), normalized=_normalize(kind, value, m)))
            seen_spans.append((m.start(), m.end()))
    entities.sort(key=lambda e: (e.start, e.kind))
    return entities


def entities_of_kind(entities, kind):
    return [e for e in entities if e.kind == kind]


def unique_values(entities, kind):
    out, seen = [], set()
    for e in entities:
        if e.kind == kind and e.value.lower() not in seen:
            seen.add(e.value.lower())
            out.append(e.value)
    return out


def attach_entities(clauses):
    """Extract per-clause entities and return the flat list."""
    flat = []
    for clause in clauses:
        clause.entities = [e.to_dict() for e in extract_entities(clause.text)]
        flat.extend(extract_entities(clause.text))
    return flat
