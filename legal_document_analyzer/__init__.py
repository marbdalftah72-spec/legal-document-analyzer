"""Legal Document Analyzer — clause classification, risk scoring, obligation
and entity extraction, validation, reporting, persistence, search, and diff
for contracts and other legal texts. Python standard library only."""

from .analyzer import analyze_text, analyze_file
from .api import AnalyzerAPI
from .config import AnalyzerConfig
from .models import AnalysisResult, Clause, ClauseType, Document, Severity
from .exceptions import LegalAnalyzerError, EmptyDocumentError, ValidationError

__version__ = "1.0.0"
__all__ = [
    "analyze_text", "analyze_file", "AnalyzerAPI", "AnalyzerConfig",
    "AnalysisResult", "Clause", "ClauseType", "Document", "Severity",
    "LegalAnalyzerError", "EmptyDocumentError", "ValidationError", "__version__",
]
