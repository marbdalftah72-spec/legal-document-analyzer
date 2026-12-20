"""Rule-based risk detection and document risk scoring."""
import re

from .models import RiskFinding, Severity
from .utils import truncate

# rule_id, title, severity, score, regex, recommendation
RULES = [
    ("unlimited-liability", "Unlimited liability", Severity.CRITICAL, 30,
     r"unlimited liability|liability shall be unlimited",
     "Negotiate a liability cap tied to fees paid."),
    ("indemnity", "Indemnification obligation", Severity.HIGH, 18,
     r"\bindemnif\w+|hold harmless",
     "Check scope, exclusions, and whether indemnity is mutual."),
    ("auto-renewal", "Automatic renewal", Severity.MEDIUM, 12,
     r"automatically renew|auto-?renew",
     "Diary the notice window for non-renewal."),
    ("penalty", "Penalty / liquidated damages", Severity.HIGH, 16,
     r"liquidated damages|penalty of|penalt(?:y|ies)\b",
     "Verify the amount is a genuine pre-estimate, not punitive."),
    ("termination-for-convenience", "Termination for convenience (counterparty)", Severity.MEDIUM, 10,
     r"terminate (?:this agreement )?for convenience|terminate at any time",
     "Seek a minimum notice period and wind-down compensation."),
    ("non-compete", "Non-compete restriction", Severity.HIGH, 16,
     r"non-?compete|shall not compete|not engage in any competing",
     "Check duration, geography, and enforceability."),
    ("exclusivity", "Exclusivity commitment", Severity.MEDIUM, 10,
     r"\bexclusiv(?:e|ity)\b",
     "Confirm exclusivity scope and carve-outs."),
    ("ip-assignment", "Broad IP assignment", Severity.HIGH, 15,
     r"all (?:intellectual property|inventions|work product).{0,40}(?:assign|belong|property of)",
     "Retain pre-existing IP and a licence-back where needed."),
    ("as-is", "As-is / warranty disclaimer", Severity.MEDIUM, 10,
     r"as is|disclaim\w* all warranties|no warranty",
     "Request minimum warranties for core deliverables."),
    ("unilateral-change", "Unilateral change right", Severity.HIGH, 15,
     r"(?:may|right to) (?:modify|change|amend).{0,40}(?:at any time|without notice|sole discretion)",
     "Require advance notice and a termination right on material change."),
    ("sole-discretion", "Sole discretion language", Severity.MEDIUM, 8,
     r"sole discretion",
     "Replace with reasonableness standard where possible."),
    ("perpetual", "Perpetual / irrevocable commitment", Severity.MEDIUM, 10,
     r"\bperpetual\b|\birrevocable\b",
     "Time-limit obligations or add review points."),
    ("personal-guarantee", "Personal guarantee", Severity.CRITICAL, 28,
     r"personal guarantee|personally guarantee|guarantor",
     "Avoid personal exposure; cap or remove the guarantee."),
    ("arbitration-waiver", "Class-action / jury waiver", Severity.MEDIUM, 9,
     r"waiv\w+.{0,30}(?:jury|class action)|binding arbitration",
     "Understand dispute forum and cost implications."),
    ("late-interest", "High late-payment interest", Severity.MEDIUM, 9,
     r"interest.{0,30}(?:1\.5|2|3)\s?%\s*(?:per month|monthly)",
     "Negotiate a lower rate and a cure period."),
    ("confidentiality-breach", "Confidentiality without time limit", Severity.LOW, 6,
     r"confidential.{0,60}(?:in perpetuity|indefinitely|without time limit)",
     "Add a survival period (e.g. 3-5 years)."),
]


def scan_clause(clause, extra_keywords=None):
    findings = []
    for rule_id, title, severity, score, pattern, recommendation in RULES:
        m = re.search(pattern, clause.text, re.I | re.S)
        if m:
            start = max(0, m.start() - 60)
            findings.append(RiskFinding(
                rule_id=rule_id, title=title, severity=severity.value, score=float(score),
                clause_index=clause.index,
                excerpt=truncate(clause.text[start:m.end() + 60], 200),
                recommendation=recommendation))
    for keyword, score in (extra_keywords or {}).items():
        if keyword.lower() in clause.text.lower():
            findings.append(RiskFinding(
                rule_id=f"custom:{keyword}", title=f"Custom keyword: {keyword}",
                severity=Severity.MEDIUM.value, score=float(score),
                clause_index=clause.index, excerpt=truncate(clause.text, 200),
                recommendation="Review custom-flagged language."))
    return findings


def scan_clauses(clauses, extra_keywords=None):
    findings = []
    for clause in clauses:
        findings.extend(scan_clause(clause, extra_keywords))
    findings.sort(key=lambda f: -f.score)
    return findings


def document_risk_score(findings):
    """Diminishing-returns aggregation capped at 100."""
    if not findings:
        return 0.0
    remaining = 100.0
    for f in sorted(findings, key=lambda x: -x.score):
        remaining -= remaining * (f.score / 100.0)
    return round(100.0 - remaining, 2)


def risk_level(score, config=None):
    high = config.high_risk_threshold if config else 70.0
    medium = config.medium_risk_threshold if config else 40.0
    if score >= high:
        return "high"
    if score >= medium:
        return "medium"
    return "low"
