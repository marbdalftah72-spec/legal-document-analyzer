"""Pipeline orchestrator: parse -> classify -> extract -> risk -> validate."""
from . import clause_classifier, entity_extractor, obligations as obligations_mod
from . import parser, risk_engine, summarizer, validator
from .config import AnalyzerConfig
from .models import AnalysisResult
from .utils import readability


def analyze_text(text, title="", source="", config=None):
    config = config or AnalyzerConfig()
    document = parser.parse_document(text, title=title, source=source,
                                     max_chars=config.max_document_chars)
    clauses = parser.split_clauses(document)
    clause_classifier.classify_clauses(clauses)
    entities = entity_extractor.attach_entities(clauses)
    # Whole-document entities catch preamble/title mentions too.
    doc_entities = entity_extractor.extract_entities(document.text)
    risks = risk_engine.scan_clauses(clauses, config.extra_risk_keywords)
    score = risk_engine.document_risk_score(risks)
    result = AnalysisResult(
        document=document,
        clauses=clauses,
        entities=doc_entities,
        risks=risks,
        obligations=obligations_mod.extract_obligations(clauses),
        issues=validator.validate(document, clauses, config),
        summary=summarizer.summarize(document.text, config.summary_sentences),
        risk_score=score,
        risk_level=risk_engine.risk_level(score, config),
        clause_type_counts=clause_classifier.type_counts(clauses),
        readability_score=readability(document.text),
        parties=entity_extractor.unique_values(doc_entities, "party"),
        key_dates=entity_extractor.unique_values(doc_entities, "date"),
        key_amounts=entity_extractor.unique_values(doc_entities, "money"),
    )
    return result


def analyze_file(path, config=None):
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    return analyze_text(text, source=str(path), config=config)
