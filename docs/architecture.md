# Architecture

## Pipeline

```
text ─▶ parser.parse_document ─▶ parser.split_clauses
     ─▶ clause_classifier.classify_clauses
     ─▶ entity_extractor.attach_entities / extract_entities
     ─▶ risk_engine.scan_clauses ─▶ document_risk_score / risk_level
     ─▶ obligations.extract_obligations
     ─▶ validator.validate
     ─▶ summarizer.summarize
     ─▶ AnalysisResult ─▶ reporting.render / persistence.DocumentStore
```

`analyzer.analyze_text` orchestrates the pipeline; `api.AnalyzerAPI` wraps it
in a dict-in/dict-out facade; `cli.main` exposes it on the command line.

## Modules (22 files, incl. __init__/__main__)

| Module | Responsibility |
|---|---|
| `exceptions` | Typed error hierarchy |
| `config` | `AnalyzerConfig` thresholds/limits, validated |
| `utils` | Normalization, sentences, readability, similarity |
| `models` | Dataclasses: Document, Clause, Entity, RiskFinding, … |
| `tokenizer` | Offset tokens, frequencies, n-grams |
| `parser` | Heading detection, clause segmentation |
| `clause_classifier` | Weighted keyword rules, 16 types, confidence |
| `entity_extractor` | Dates/money/percents/contacts/parties/defined terms |
| `risk_engine` | 16 risk rules + custom keywords, score aggregation |
| `obligations` | Modal-verb obligation + deadline extraction |
| `summarizer` | Extractive summary, keywords |
| `validator` | Completeness and quality checks |
| `reporting` | text / Markdown / HTML / JSON renderers |
| `persistence` | JSON document store (atomic writes) |
| `search` | TF-IDF inverted index over clauses |
| `diff` | Clause-level version comparison |
| `templates` | Built-in NDA / services sample contracts |
| `analyzer`, `api`, `cli` | Pipeline, facade, command line |

## Design decisions

- **Stdlib only** — runs anywhere Python 3.9+ runs; no install step.
- **Deterministic rules** — every classification/risk is explainable and
  reproducible; no model downloads, no network.
- **JSON-safe everywhere** — every model has `to_dict()`; the API returns
  plain dicts so an HTTP layer can be added without changes.
- **Diminishing-returns risk score** — each finding consumes a fraction of
  the remaining headroom, so scores approach but never exceed 100.
- **Atomic persistence** — writes go to a temp file then `os.replace`.
