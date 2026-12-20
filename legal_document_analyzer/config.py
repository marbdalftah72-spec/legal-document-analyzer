"""Configuration for analysis thresholds and limits."""
from dataclasses import dataclass, field

from .exceptions import ConfigurationError

DEFAULT_REQUIRED_CLAUSES = (
    "payment", "termination", "confidentiality", "liability", "governing_law",
)


@dataclass
class AnalyzerConfig:
    """Tunable settings; validated on construction."""

    max_document_chars: int = 2_000_000
    max_sentence_words: int = 60
    summary_sentences: int = 5
    high_risk_threshold: float = 70.0
    medium_risk_threshold: float = 40.0
    required_clause_types: tuple = DEFAULT_REQUIRED_CLAUSES
    min_clause_chars: int = 10
    language: str = "en"
    extra_risk_keywords: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.max_document_chars <= 0:
            raise ConfigurationError("max_document_chars must be positive")
        if self.max_sentence_words < 5:
            raise ConfigurationError("max_sentence_words must be at least 5")
        if self.summary_sentences < 1:
            raise ConfigurationError("summary_sentences must be at least 1")
        if not (0 <= self.medium_risk_threshold <= self.high_risk_threshold <= 100):
            raise ConfigurationError("risk thresholds must satisfy 0 <= medium <= high <= 100")
        if self.min_clause_chars < 0:
            raise ConfigurationError("min_clause_chars cannot be negative")
        self.required_clause_types = tuple(self.required_clause_types)

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ConfigurationError("config must be a dict")
        known = {f for f in cls.__dataclass_fields__}
        unknown = set(data) - known
        if unknown:
            raise ConfigurationError(f"unknown config keys: {sorted(unknown)}")
        return cls(**data)

    def to_dict(self):
        return {
            "max_document_chars": self.max_document_chars,
            "max_sentence_words": self.max_sentence_words,
            "summary_sentences": self.summary_sentences,
            "high_risk_threshold": self.high_risk_threshold,
            "medium_risk_threshold": self.medium_risk_threshold,
            "required_clause_types": list(self.required_clause_types),
            "min_clause_chars": self.min_clause_chars,
            "language": self.language,
            "extra_risk_keywords": dict(self.extra_risk_keywords),
        }
