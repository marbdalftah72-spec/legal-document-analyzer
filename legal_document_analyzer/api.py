"""API-like facade: a stable, dict-in/dict-out interface over the pipeline.

This mirrors what an HTTP layer would expose, without needing a server:
every method returns JSON-safe dicts (or lists of them) and raises
LegalAnalyzerError subclasses for client errors.
"""
from . import analyzer, diff as diff_mod, reporting, summarizer, validator
from .clause_classifier import classify_text
from .config import AnalyzerConfig
from .entity_extractor import extract_entities
from .exceptions import ValidationError
from .persistence import DocumentStore
from .search import ClauseIndex


class AnalyzerAPI:
    def __init__(self, config=None, store_directory=None):
        self.config = config or AnalyzerConfig()
        self.store = DocumentStore(store_directory) if store_directory else None
        self.index = ClauseIndex()
        self._results = {}

    # -- core -------------------------------------------------------------
    def analyze(self, payload):
        """payload: {"text": str, "title": str?, "format": str?, "save": bool?}"""
        if not isinstance(payload, dict) or not payload.get("text"):
            raise ValidationError("payload must include non-empty 'text'")
        result = analyzer.analyze_text(payload["text"], title=payload.get("title", ""),
                                       config=self.config)
        self._results[result.document.doc_id] = result
        self.index.add_document(result)
        if payload.get("save") and self.store:
            self.store.save(result)
        fmt = payload.get("format")
        if fmt:
            return {"doc_id": result.document.doc_id, "format": fmt,
                    "report": reporting.render(result, fmt)}
        return result.to_dict()

    def analyze_file(self, path, fmt=None):
        result = analyzer.analyze_file(path, config=self.config)
        self._results[result.document.doc_id] = result
        self.index.add_document(result)
        if fmt:
            return {"doc_id": result.document.doc_id, "format": fmt,
                    "report": reporting.render(result, fmt)}
        return result.to_dict()

    # -- focused endpoints --------------------------------------------------
    def classify(self, heading, text):
        ctype, confidence, scores = classify_text(heading or "", text or "")
        return {"clause_type": ctype, "confidence": confidence, "scores": scores}

    def entities(self, text):
        return [e.to_dict() for e in extract_entities(text or "")]

    def summarize(self, text, sentences=5):
        if not (text or "").strip():
            raise ValidationError("text is required")
        return {"summary": summarizer.summarize(text, sentences),
                "keywords": summarizer.keyword_summary(text)}

    def validate(self, text, title=""):
        result = analyzer.analyze_text(text, title=title, config=self.config)
        return {"valid": validator.is_valid(result.issues),
                "issues": [i.to_dict() for i in result.issues]}

    def compare(self, old_text, new_text):
        old = analyzer.analyze_text(old_text, config=self.config)
        new = analyzer.analyze_text(new_text, config=self.config)
        out = diff_mod.compare_clauses(old.clauses, new.clauses)
        out["risk_delta"] = round(new.risk_score - old.risk_score, 2)
        return out

    def search(self, query, limit=10):
        return {"query": query, "results": self.index.search(query, limit)}

    # -- persistence --------------------------------------------------------
    def save(self, doc_id):
        if not self.store:
            raise ValidationError("no store configured")
        result = self._results.get(doc_id)
        if result is None:
            raise ValidationError(f"unknown doc_id '{doc_id}' in this session")
        return {"doc_id": doc_id, "path": self.store.save(result)}

    def load(self, doc_id):
        if not self.store:
            raise ValidationError("no store configured")
        return self.store.load(doc_id)

    def list_documents(self):
        if self.store:
            return {"documents": self.store.list_summaries()}
        return {"documents": [{"doc_id": r.document.doc_id, "title": r.document.title,
                               "risk_score": r.risk_score}
                              for r in self._results.values()]}

    def health(self):
        return {"status": "ok", "documents_indexed": len(self._results),
                "clauses_indexed": self.index.size,
                "config": self.config.to_dict()}
