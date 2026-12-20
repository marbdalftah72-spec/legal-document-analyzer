"""Report rendering: text, Markdown, HTML, and JSON."""
import json

from .utils import escape_html, truncate


def to_json(result, indent=2):
    return json.dumps(result.to_dict(), indent=indent, ensure_ascii=False)


def to_text(result):
    d = result.document
    lines = [
        f"LEGAL DOCUMENT ANALYSIS: {d.title}",
        "=" * 60,
        f"Document ID: {d.doc_id}   Words: {len(d.text.split())}   "
        f"Clauses: {len(result.clauses)}",
        f"Risk: {result.risk_score}/100 ({result.risk_level})   "
        f"Readability: {result.readability_score}",
        "",
        "PARTIES: " + (", ".join(result.parties) or "none detected"),
        "KEY DATES: " + (", ".join(result.key_dates) or "none detected"),
        "KEY AMOUNTS: " + (", ".join(result.key_amounts) or "none detected"),
        "",
        "SUMMARY",
        "-------",
    ]
    lines += [f"- {s}" for s in result.summary] or ["- (none)"]
    lines += ["", "CLAUSES", "-------"]
    for c in result.clauses:
        lines.append(f"[{c.index}] {c.heading} ({c.clause_type}, conf {c.confidence})")
    lines += ["", "RISKS", "-----"]
    if result.risks:
        for r in result.risks:
            lines.append(f"- [{r.severity.upper()}] {r.title} (clause {r.clause_index}): "
                         f"{r.recommendation}")
    else:
        lines.append("- No risk patterns detected.")
    lines += ["", "OBLIGATIONS", "-----------"]
    if result.obligations:
        for o in result.obligations:
            lines.append(f"- {o.actor} {o.modal} {truncate(o.action, 120)}"
                         + (f" ({o.deadline})" if o.deadline else ""))
    else:
        lines.append("- None extracted.")
    lines += ["", "VALIDATION ISSUES", "-----------------"]
    if result.issues:
        for i in result.issues:
            lines.append(f"- [{i.severity}] {i.code}: {i.message}")
    else:
        lines.append("- None.")
    return "\n".join(lines) + "\n"


def to_markdown(result):
    d = result.document
    out = [f"# Legal Document Analysis: {d.title}", "",
           f"- **Document ID:** `{d.doc_id}`",
           f"- **Words:** {len(d.text.split())}  **Clauses:** {len(result.clauses)}",
           f"- **Risk score:** {result.risk_score}/100 ({result.risk_level})",
           f"- **Readability:** {result.readability_score}", "",
           "## Parties", ""]
    out += [f"- {p}" for p in result.parties] or ["- None detected"]
    out += ["", "## Key dates", ""]
    out += [f"- {x}" for x in result.key_dates] or ["- None detected"]
    out += ["", "## Key amounts", ""]
    out += [f"- {x}" for x in result.key_amounts] or ["- None detected"]
    out += ["", "## Summary", ""]
    out += [f"- {s}" for s in result.summary] or ["- (none)"]
    out += ["", "## Clauses", "", "| # | Heading | Type | Confidence | Words |",
            "|---|---|---|---|---|"]
    for c in result.clauses:
        out.append(f"| {c.index} | {c.heading} | {c.clause_type} | {c.confidence} | {c.word_count} |")
    out += ["", "## Risks", ""]
    if result.risks:
        for r in result.risks:
            out.append(f"- **[{r.severity}] {r.title}** (clause {r.clause_index}) — {r.recommendation}")
            out.append(f"  > {r.excerpt}")
    else:
        out.append("- No risk patterns detected.")
    out += ["", "## Obligations", ""]
    out += [f"- **{o.actor}** {o.modal} {o.action}" for o in result.obligations] or ["- None extracted."]
    out += ["", "## Validation issues", ""]
    out += [f"- [{i.severity}] `{i.code}`: {i.message}" for i in result.issues] or ["- None."]
    return "\n".join(out) + "\n"


def to_html(result):
    d = result.document
    esc = escape_html
    risks = "".join(
        f"<li><strong>[{esc(r.severity)}] {esc(r.title)}</strong> "
        f"(clause {r.clause_index}) — {esc(r.recommendation)}<br><em>{esc(r.excerpt)}</em></li>"
        for r in result.risks) or "<li>No risk patterns detected.</li>"
    clauses = "".join(
        f"<tr><td>{c.index}</td><td>{esc(c.heading)}</td><td>{esc(c.clause_type)}</td>"
        f"<td>{c.confidence}</td><td>{c.word_count}</td></tr>" for c in result.clauses)
    summary = "".join(f"<li>{esc(s)}</li>" for s in result.summary) or "<li>(none)</li>"
    obligations = "".join(
        f"<li><strong>{esc(o.actor)}</strong> {esc(o.modal)} {esc(o.action)}</li>"
        for o in result.obligations) or "<li>None extracted.</li>"
    issues = "".join(
        f"<li>[{esc(i.severity)}] {esc(i.code)}: {esc(i.message)}</li>"
        for i in result.issues) or "<li>None.</li>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Analysis: {esc(d.title)}</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;max-width:900px}}
table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:.35rem .6rem}}</style>
</head><body>
<h1>Legal Document Analysis: {esc(d.title)}</h1>
<p>Risk score: <strong>{result.risk_score}/100 ({esc(result.risk_level)})</strong> ·
Readability: {result.readability_score} · Clauses: {len(result.clauses)}</p>
<h2>Summary</h2><ul>{summary}</ul>
<h2>Clauses</h2><table><tr><th>#</th><th>Heading</th><th>Type</th><th>Confidence</th><th>Words</th></tr>{clauses}</table>
<h2>Risks</h2><ul>{risks}</ul>
<h2>Obligations</h2><ul>{obligations}</ul>
<h2>Validation issues</h2><ul>{issues}</ul>
</body></html>
"""


RENDERERS = {"text": to_text, "markdown": to_markdown, "md": to_markdown,
             "html": to_html, "json": to_json}


def render(result, fmt="text"):
    fmt = (fmt or "text").lower()
    if fmt not in RENDERERS:
        raise ValueError(f"unknown format '{fmt}'; choose from {sorted(RENDERERS)}")
    return RENDERERS[fmt](result)
