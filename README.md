# Legal Document Analyzer

A dependency-free (Python standard library only) toolkit that reads contracts
and other legal documents and produces a structured analysis: clause
segmentation and classification, risk detection with recommendations,
obligation extraction, entity extraction (parties, dates, amounts),
completeness/quality validation, extractive summarization, multi-format
reporting, JSON persistence, full-text clause search, and version diffing.

> This tool surfaces patterns for human review. It is not legal advice.

## Features

- **Parser** — splits documents into clauses using ARTICLE / SECTION /
  numbered / ALL-CAPS / Markdown headings, with paragraph fallback.
- **Clause classifier** — 16 clause types (payment, termination,
  confidentiality, liability, indemnity, governing law, dispute, warranty,
  intellectual property, force majeure, notice, assignment, term,
  definitions, obligations, general) with confidence scores.
- **Risk engine** — 16 rules (unlimited liability, indemnity, auto-renewal,
  penalties, non-compete, unilateral change, personal guarantee, …) plus
  custom keywords; diminishing-returns document risk score 0–100.
- **Obligations** — who *shall / must / will / agrees to* do what, with deadlines.
- **Entities** — dates (normalized to ISO), money, percents, emails, URLs,
  durations, parties (… LLC / Inc. / Ltd.), and defined terms.
- **Validator** — missing required clauses, placeholders (TBD/TODO),
  unbalanced quotes/parentheses, duplicate headings, long sentences,
  missing signature block.
- **Summarizer** — extractive summary + keyword extraction.
- **Reporting** — text, Markdown, HTML, and JSON reports.
- **Persistence** — JSON document store with save/load/list/search.
- **Search** — TF-IDF inverted index over clauses across documents.
- **Diff** — clause-level added / removed / changed / unchanged comparison.
- **Interfaces** — CLI (`python -m legal_document_analyzer …`) and an
  API-like facade (`AnalyzerAPI`, dict-in/dict-out, JSON-safe).

## Quick start

```bash
cd project35-legal-document-analyzer

# Analyze a built-in template
python3 -m legal_document_analyzer analyze --template services --format markdown

# Analyze your own file, persist the result
python3 -m legal_document_analyzer analyze examples/sample_contract.txt \
    --format text --store ./store

# Compare two versions / validate / search the store
python3 -m legal_document_analyzer compare old.txt new.txt
python3 -m legal_document_analyzer validate examples/sample_contract.txt
python3 -m legal_document_analyzer search ./store indemnify
python3 -m legal_document_analyzer templates
python3 -m legal_document_analyzer health
```

## Python API

```python
from legal_document_analyzer import AnalyzerAPI, analyze_text

result = analyze_text(open("contract.txt").read(), title="MSA")
print(result.risk_score, result.risk_level)
for risk in result.risks:
    print(risk.severity, risk.title, "->", risk.recommendation)

api = AnalyzerAPI(store_directory="./store")
payload = api.analyze({"text": "...", "title": "NDA", "save": True})
print(api.search("confidential"))
print(api.compare(old_text, new_text)["summary"])
```

## Configuration

```python
from legal_document_analyzer import AnalyzerConfig
config = AnalyzerConfig(
    required_clause_types=("payment", "termination", "governing_law"),
    summary_sentences=3,
    extra_risk_keywords={"most favoured": 12},
)
```

## Project layout

```
legal_document_analyzer/   # 22 modules: parser, classifier, risk engine, …
tests/                     # unittest suite (50+ tests)
docs/                      # architecture, usage, API reference
examples/                  # sample contract
```

## Running tests

```bash
python3 -m unittest discover -s tests -v
```

## Requirements

Python 3.9+. No third-party packages.

## Author

Ammar, AI Engineer.

## License

MIT — see [LICENSE](LICENSE).


---

## 🖼️ Project Snapshot

![Legal Document Analyzer cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Legal%20Document%20Analyzer&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Legal Document Analyzer repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=legal-document-analyzer&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
