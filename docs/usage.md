# Usage

## CLI

```bash
# Analyze (file, stdin with -, or a built-in template)
python3 -m legal_document_analyzer analyze contract.txt --format markdown
cat contract.txt | python3 -m legal_document_analyzer analyze - --format json
python3 -m legal_document_analyzer analyze --template nda
python3 -m legal_document_analyzer analyze contract.txt --output report.html --format html
python3 -m legal_document_analyzer analyze contract.txt --store ./store

# Compare / validate / search / misc
python3 -m legal_document_analyzer compare v1.txt v2.txt
python3 -m legal_document_analyzer validate contract.txt   # exit 1 if invalid
python3 -m legal_document_analyzer search ./store "governing law"
python3 -m legal_document_analyzer templates
python3 -m legal_document_analyzer health
```

Exit codes: `0` success, `1` validation failed, `2` usage/IO/analysis error.

## Python

```python
from legal_document_analyzer import analyze_text, AnalyzerConfig

result = analyze_text(text, title="Vendor MSA")
result.risk_score            # 0..100
result.risk_level            # low | medium | high
result.clause_type_counts    # {"payment": 1, ...}
result.parties, result.key_dates, result.key_amounts
result.summary               # list of sentences
result.risks                 # RiskFinding list, highest score first
result.obligations           # Obligation list
result.issues                # ValidationIssue list
result.to_dict()             # JSON-safe dict
```

Custom risk keywords and required clauses come from `AnalyzerConfig`;
see `docs/api.md` for the full facade reference.
