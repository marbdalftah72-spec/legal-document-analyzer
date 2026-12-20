# API reference (`AnalyzerAPI`)

All methods return JSON-safe dicts/lists. Client errors raise
`LegalAnalyzerError` subclasses (`ValidationError`, `EmptyDocumentError`,
`NotFoundError`, …).

| Method | Input | Output |
|---|---|---|
| `analyze(payload)` | `{"text", "title"?, "format"?, "save"?}` | Full analysis dict, or `{doc_id, format, report}` |
| `analyze_file(path, fmt=None)` | path | Same as `analyze` |
| `classify(heading, text)` | strings | `{clause_type, confidence, scores}` |
| `entities(text)` | string | List of entity dicts |
| `summarize(text, sentences=5)` | string | `{summary, keywords}` |
| `validate(text, title="")` | string | `{valid, issues}` |
| `compare(old_text, new_text)` | strings | `{added, removed, changed, unchanged, summary, risk_delta}` |
| `search(query, limit=10)` | string | `{query, results}` (TF-IDF over analyzed clauses) |
| `save(doc_id)` / `load(doc_id)` | id | Persistence via configured store |
| `list_documents()` | — | `{documents: [...]}` |
| `health()` | — | `{status, documents_indexed, clauses_indexed, config}` |

## Analysis dict shape

```json
{
  "document": {"title": "...", "doc_id": "...", "source": "", "char_count": 0, "word_count": 0},
  "risk_score": 42.5, "risk_level": "medium", "readability_score": 55.1,
  "clause_type_counts": {"payment": 1},
  "parties": [], "key_dates": [], "key_amounts": [], "summary": [],
  "clauses": [], "entities": [], "risks": [], "obligations": [], "issues": []
}
```
