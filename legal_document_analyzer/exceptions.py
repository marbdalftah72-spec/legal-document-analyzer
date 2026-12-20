"""Exceptions for the Legal Document Analyzer."""


class LegalAnalyzerError(Exception):
    """Base error for all analyzer failures."""


class EmptyDocumentError(LegalAnalyzerError):
    """Raised when a document contains no usable text."""


class DocumentTooLargeError(LegalAnalyzerError):
    """Raised when a document exceeds configured size limits."""


class ParseError(LegalAnalyzerError):
    """Raised when document structure cannot be parsed."""


class ValidationError(LegalAnalyzerError):
    """Raised when input fails validation."""


class PersistenceError(LegalAnalyzerError):
    """Raised when saving or loading an analysis fails."""


class NotFoundError(LegalAnalyzerError):
    """Raised when a stored document cannot be found."""


class ConfigurationError(LegalAnalyzerError):
    """Raised for invalid configuration values."""
