"""Keyword-scored clause classification with confidence."""
import re

from .models import ClauseType

# type -> {phrase: weight}; heading matches count double.
RULES = {
    ClauseType.PAYMENT: {"payment": 3, "pay": 1, "fee": 2, "invoice": 3, "price": 2,
                         "amount due": 3, "compensation": 2, "salary": 2, "rent": 2,
                         "late fee": 3, "billing": 2, "purchase price": 3},
    ClauseType.TERMINATION: {"termination": 3, "terminate": 3, "expiry": 2, "expire": 2,
                             "cancel": 2, "end of term": 2, "survival": 1},
    ClauseType.CONFIDENTIALITY: {"confidential": 3, "non-disclosure": 3, "nondisclosure": 3,
                                 "proprietary information": 2, "disclose": 1},
    ClauseType.LIABILITY: {"liability": 3, "liable": 2, "damages": 2, "limitation of liability": 4,
                           "consequential": 2, "in no event": 2},
    ClauseType.INDEMNITY: {"indemnify": 4, "indemnification": 4, "hold harmless": 3, "defend": 1},
    ClauseType.GOVERNING_LAW: {"governing law": 4, "governed by": 3, "jurisdiction": 3,
                               "laws of": 2, "venue": 2},
    ClauseType.DISPUTE: {"dispute": 3, "arbitration": 3, "mediation": 3, "litigation": 2,
                         "court": 1, "resolve": 1},
    ClauseType.WARRANTY: {"warranty": 3, "warrant": 3, "as is": 2, "merchantability": 3,
                          "fitness for": 2, "represent": 1},
    ClauseType.INTELLECTUAL_PROPERTY: {"intellectual property": 4, "copyright": 3, "patent": 3,
                                       "trademark": 3, "license": 2, "ownership": 2, "work product": 2},
    ClauseType.FORCE_MAJEURE: {"force majeure": 4, "act of god": 3, "beyond reasonable control": 3,
                               "epidemic": 1, "natural disaster": 2},
    ClauseType.NOTICE: {"notice": 3, "notify": 2, "written notice": 3, "delivered to": 1},
    ClauseType.ASSIGNMENT: {"assignment": 3, "assign": 3, "transfer": 1, "successors": 2},
    ClauseType.TERM: {"term of": 2, "effective date": 3, "commence": 2, "duration": 2,
                      "initial term": 3, "renew": 2, "renewal": 2},
    ClauseType.DEFINITIONS: {"means": 2, "defined as": 3, "definitions": 3, "refers to": 1},
    ClauseType.OBLIGATIONS: {"obligation": 3, "shall provide": 2, "agrees to": 2, "duty": 2,
                             "responsible for": 2, "undertakes": 2},
}


def _score(text, rules):
    low = " " + re.sub(r"\s+", " ", text.lower()) + " "
    total = 0
    for phrase, weight in rules.items():
        hits = low.count(phrase)
        if hits:
            total += weight * min(hits, 3)
    return total


def classify_text(heading, text):
    """Return (ClauseType value, confidence 0..1, scores dict)."""
    scores = {}
    for ctype, rules in RULES.items():
        s = _score(text, rules) + 2 * _score(heading, rules)
        if s:
            scores[ctype.value] = s
    if not scores:
        return ClauseType.GENERAL.value, 0.0, scores
    best = max(scores, key=scores.get)
    total = sum(scores.values())
    confidence = round(scores[best] / total, 3) if total else 0.0
    return best, confidence, scores


def classify_clause(clause):
    ctype, confidence, _ = classify_text(clause.heading, clause.text)
    clause.clause_type = ctype
    clause.confidence = confidence
    return clause


def classify_clauses(clauses):
    return [classify_clause(c) for c in clauses]


def type_counts(clauses):
    counts = {}
    for c in clauses:
        counts[c.clause_type] = counts.get(c.clause_type, 0) + 1
    return dict(sorted(counts.items()))
