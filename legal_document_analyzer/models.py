"""Core data models. All models serialize to plain dicts (JSON-safe)."""
from dataclasses import dataclass, field, asdict
from enum import Enum


class ClauseType(str, Enum):
    PAYMENT = "payment"
    TERMINATION = "termination"
    CONFIDENTIALITY = "confidentiality"
    LIABILITY = "liability"
    INDEMNITY = "indemnity"
    GOVERNING_LAW = "governing_law"
    DISPUTE = "dispute"
    WARRANTY = "warranty"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    FORCE_MAJEURE = "force_majeure"
    NOTICE = "notice"
    ASSIGNMENT = "assignment"
    TERM = "term"
    DEFINITIONS = "definitions"
    OBLIGATIONS = "obligations"
    GENERAL = "general"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Entity:
    kind: str  # date | money | percent | email | url | party | defined_term | duration
    value: str
    start: int = -1
    end: int = -1
    normalized: str = ""

    def to_dict(self):
        return asdict(self)


@dataclass
class Clause:
    index: int
    heading: str
    text: str
    clause_type: str = ClauseType.GENERAL.value
    confidence: float = 0.0
    entities: list = field(default_factory=list)

    @property
    def word_count(self):
        return len(self.text.split())

    def to_dict(self):
        d = asdict(self)
        d["word_count"] = self.word_count
        return d


@dataclass
class RiskFinding:
    rule_id: str
    title: str
    severity: str
    score: float
    clause_index: int
    excerpt: str
    recommendation: str

    def to_dict(self):
        return asdict(self)


@dataclass
class Obligation:
    actor: str
    modal: str
    action: str
    clause_index: int
    deadline: str = ""

    def to_dict(self):
        return asdict(self)


@dataclass
class ValidationIssue:
    code: str
    severity: str
    message: str
    clause_index: int = -1

    def to_dict(self):
        return asdict(self)


@dataclass
class Document:
    title: str
    text: str
    doc_id: str = ""
    source: str = ""

    def to_dict(self):
        return {"title": self.title, "doc_id": self.doc_id, "source": self.source,
                "char_count": len(self.text), "word_count": len(self.text.split())}


@dataclass
class AnalysisResult:
    document: Document
    clauses: list = field(default_factory=list)
    entities: list = field(default_factory=list)
    risks: list = field(default_factory=list)
    obligations: list = field(default_factory=list)
    issues: list = field(default_factory=list)
    summary: list = field(default_factory=list)
    risk_score: float = 0.0
    risk_level: str = "low"
    clause_type_counts: dict = field(default_factory=dict)
    readability_score: float = 0.0
    parties: list = field(default_factory=list)
    key_dates: list = field(default_factory=list)
    key_amounts: list = field(default_factory=list)

    def to_dict(self):
        return {
            "document": self.document.to_dict(),
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "readability_score": self.readability_score,
            "clause_type_counts": dict(self.clause_type_counts),
            "parties": list(self.parties),
            "key_dates": list(self.key_dates),
            "key_amounts": list(self.key_amounts),
            "summary": list(self.summary),
            "clauses": [c.to_dict() for c in self.clauses],
            "entities": [e.to_dict() for e in self.entities],
            "risks": [r.to_dict() for r in self.risks],
            "obligations": [o.to_dict() for o in self.obligations],
            "issues": [i.to_dict() for i in self.issues],
        }
