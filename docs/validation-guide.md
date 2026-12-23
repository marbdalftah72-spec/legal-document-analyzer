# Validation Guide

This guide complements the README and existing documentation for **Legal Document Analyzer** (clause classification, risk scoring, obligation/entity extraction, validation, search and diff). It records checks that keep changes safe and test scenarios worth adding next.

## Validation checklist

- Keep sample documents synthetic; never commit real contracts or personal data.
- Test empty documents, documents without clauses, and ambiguous obligation language.
- Assert extracted entities keep original text spans; check diff when a clause is added, removed and reworded.

## Suggested test additions

- Add a golden-file test for a synthetic contract with known clauses and risk scores.
- Check risk scoring is monotonic when a high-risk clause is added.

## Running the existing tests

From the repository root, run the project's documented test command. For `unittest`-style suites:

```bash
python -m unittest discover -s tests -v
```

If `pytest` is available, `python -m pytest -q` runs the same suite. A change is ready when the full suite passes and new behaviour ships with a test that fails without the change.

## Contribution notes

- Keep examples synthetic and self-contained; do not commit real personal data, credentials or private documents.
- Prefer small, focused commits stating the behaviour changed.
- Update README/API documentation in the same change whenever public behaviour changes.
