"""Command-line interface.

Examples:
  python -m legal_document_analyzer analyze contract.txt --format markdown
  python -m legal_document_analyzer analyze --template services --format json
  python -m legal_document_analyzer compare old.txt new.txt
  python -m legal_document_analyzer search ./store "indemnify"
  python -m legal_document_analyzer templates
"""
import argparse
import json
import sys

from . import analyzer, reporting, templates
from .api import AnalyzerAPI
from .config import AnalyzerConfig
from .exceptions import LegalAnalyzerError
from .persistence import DocumentStore


def _read_input(args):
    if getattr(args, "template", None):
        return templates.get_template(args.template)
    if args.file == "-":
        return sys.stdin.read()
    with open(args.file, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def build_parser():
    p = argparse.ArgumentParser(prog="legal-analyzer",
                                description="Analyze legal documents: clauses, risks, "
                                            "obligations, entities, validation.")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("analyze", help="Analyze a document file (or - for stdin)")
    a.add_argument("file", nargs="?", default="-")
    a.add_argument("--template", choices=templates.list_templates(),
                   help="Analyze a built-in template instead of a file")
    a.add_argument("--title", default="")
    a.add_argument("--format", default="text",
                   choices=["text", "markdown", "md", "html", "json"])
    a.add_argument("--output", help="Write report to this file instead of stdout")
    a.add_argument("--store", help="Directory to persist the analysis JSON")
    a.add_argument("--summary-sentences", type=int, default=5)

    c = sub.add_parser("compare", help="Compare two document versions")
    c.add_argument("old")
    c.add_argument("new")

    v = sub.add_parser("validate", help="Validate a document, exit 1 if invalid")
    v.add_argument("file")

    s = sub.add_parser("search", help="Search a persisted store")
    s.add_argument("store")
    s.add_argument("query")

    sub.add_parser("templates", help="List built-in templates")
    sub.add_parser("health", help="Print API health/config as JSON")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "templates":
            print("\n".join(templates.list_templates()))
            return 0
        if args.command == "health":
            print(json.dumps(AnalyzerAPI().health(), indent=2))
            return 0
        if args.command == "analyze":
            config = AnalyzerConfig(summary_sentences=args.summary_sentences)
            result = analyzer.analyze_text(_read_input(args), title=args.title, config=config)
            report = reporting.render(result, args.format)
            if args.store:
                DocumentStore(args.store).save(result)
            if args.output:
                with open(args.output, "w", encoding="utf-8") as fh:
                    fh.write(report)
                print(f"Report written to {args.output} (doc_id={result.document.doc_id})")
            else:
                print(report)
            return 0
        if args.command == "compare":
            with open(args.old, encoding="utf-8", errors="replace") as fh:
                old_text = fh.read()
            with open(args.new, encoding="utf-8", errors="replace") as fh:
                new_text = fh.read()
            print(json.dumps(AnalyzerAPI().compare(old_text, new_text), indent=2))
            return 0
        if args.command == "validate":
            with open(args.file, encoding="utf-8", errors="replace") as fh:
                outcome = AnalyzerAPI().validate(fh.read())
            print(json.dumps(outcome, indent=2))
            return 0 if outcome["valid"] else 1
        if args.command == "search":
            hits = DocumentStore(args.store).search(args.query)
            print(json.dumps(hits, indent=2))
            return 0
    except (LegalAnalyzerError, OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
