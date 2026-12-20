"""Obligation extraction: who shall/must/will do what, by when."""
import re

from .models import Obligation
from .utils import split_sentences, truncate

_MODAL_RE = re.compile(
    r"^(?P<actor>(?:The\s+)?[A-Z][A-Za-z&' ]{1,40}?)\s+"
    r"(?P<modal>shall not|must not|shall|must|will|agrees to|undertakes to|is required to)\s+"
    r"(?P<action>.+)$")
_DEADLINE_RE = re.compile(
    r"\b(?:within|no later than|by|before)\s+(\d+\s?(?:days?|weeks?|months?)|"
    r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+\d{1,2},?\s*\d{4}|\d{4}-\d{2}-\d{2})", re.I)
_NEGATIVE = {"shall not", "must not"}


def extract_from_clause(clause):
    obligations = []
    for sentence in split_sentences(clause.text):
        m = _MODAL_RE.match(sentence.strip())
        if not m:
            continue
        actor = m.group("actor").strip()
        if len(actor.split()) > 6:
            continue
        deadline = _DEADLINE_RE.search(sentence)
        obligations.append(Obligation(
            actor=actor, modal=m.group("modal"),
            action=truncate(m.group("action").rstrip("."), 220),
            clause_index=clause.index,
            deadline=deadline.group(0) if deadline else ""))
    return obligations


def extract_obligations(clauses):
    out = []
    for clause in clauses:
        out.extend(extract_from_clause(clause))
    return out


def obligations_by_actor(obligations):
    grouped = {}
    for ob in obligations:
        grouped.setdefault(ob.actor, []).append(ob)
    return grouped


def negative_obligations(obligations):
    return [o for o in obligations if o.modal in _NEGATIVE]
