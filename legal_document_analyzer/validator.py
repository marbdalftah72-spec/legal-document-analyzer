"""Document quality / completeness validation."""
import re
from collections import Counter

from .config import AnalyzerConfig
from .models import ValidationIssue, Severity
from .utils import split_sentences, words


def validate(document, clauses, config=None):
    config = config or AnalyzerConfig()
    issues = []
    present = {c.clause_type for c in clauses}
    for required in config.required_clause_types:
        if required not in present:
            issues.append(ValidationIssue(
                code="missing-clause", severity=Severity.MEDIUM.value,
                message=f"No {required.replace('_', ' ')} clause detected."))
    headings = [c.heading.lower() for c in clauses]
    for heading, count in Counter(headings).items():
        if count > 1 and heading not in ("preamble",):
            issues.append(ValidationIssue(
                code="duplicate-heading", severity=Severity.LOW.value,
                message=f"Heading '{heading}' appears {count} times."))
    for clause in clauses:
        if len(clause.text) < config.min_clause_chars:
            issues.append(ValidationIssue(
                code="short-clause", severity=Severity.LOW.value,
                message=f"Clause '{clause.heading}' is very short.",
                clause_index=clause.index))
        for sentence in split_sentences(clause.text):
            if len(words(sentence)) > config.max_sentence_words:
                issues.append(ValidationIssue(
                    code="long-sentence", severity=Severity.LOW.value,
                    message=(f"Sentence of {len(words(sentence))} words in "
                             f"'{clause.heading}' may be hard to parse."),
                    clause_index=clause.index))
                break
        if clause.text.count('"') % 2 == 1:
            issues.append(ValidationIssue(
                code="unbalanced-quotes", severity=Severity.MEDIUM.value,
                message=f"Unbalanced double quotes in '{clause.heading}'.",
                clause_index=clause.index))
        if clause.text.count("(") != clause.text.count(")"):
            issues.append(ValidationIssue(
                code="unbalanced-parens", severity=Severity.MEDIUM.value,
                message=f"Unbalanced parentheses in '{clause.heading}'.",
                clause_index=clause.index))
        if re.search(r"\b(TBD|TODO|XXX|\[insert|\[___)", clause.text, re.I):
            issues.append(ValidationIssue(
                code="placeholder", severity=Severity.HIGH.value,
                message=f"Unresolved placeholder in '{clause.heading}'.",
                clause_index=clause.index))
    if not re.search(r"\bsign", document.text, re.I):
        issues.append(ValidationIssue(
            code="no-signature-block", severity=Severity.LOW.value,
            message="No signature block detected."))
    if len(words(document.text)) < 50:
        issues.append(ValidationIssue(
            code="very-short-document", severity=Severity.MEDIUM.value,
            message="Document has fewer than 50 words."))
    return issues


def is_valid(issues):
    return not any(i.severity in (Severity.HIGH.value, Severity.CRITICAL.value) for i in issues)
