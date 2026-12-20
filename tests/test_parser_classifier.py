import unittest

from legal_document_analyzer import parser, templates
from legal_document_analyzer.clause_classifier import classify_text, type_counts
from legal_document_analyzer.exceptions import EmptyDocumentError, DocumentTooLargeError
from legal_document_analyzer.models import Clause


class TestParser(unittest.TestCase):
    def test_empty_raises(self):
        with self.assertRaises(EmptyDocumentError):
            parser.parse_document("   ")

    def test_too_large_raises(self):
        with self.assertRaises(DocumentTooLargeError):
            parser.parse_document("x" * 100, max_chars=10)

    def test_title_inferred(self):
        doc = parser.parse_document("MY CONTRACT\n\nBody text here.")
        self.assertEqual(doc.title, "MY CONTRACT")

    def test_title_override(self):
        doc = parser.parse_document("Body.", title="Given")
        self.assertEqual(doc.title, "Given")

    def test_doc_id_stable(self):
        a = parser.parse_document("Same text.", title="T")
        b = parser.parse_document("Same text.", title="T")
        self.assertEqual(a.doc_id, b.doc_id)
        self.assertEqual(len(a.doc_id), 16)

    def test_numbered_headings_split(self):
        doc = parser.parse_document(templates.get_template("services"))
        clauses = parser.split_clauses(doc)
        headings = [c.heading for c in clauses]
        self.assertIn("Payment", headings)
        self.assertGreaterEqual(len(clauses), 8)

    def test_markdown_headings(self):
        doc = parser.parse_document("# Title\n\nIntro.\n\n## Payment\nPay the fee.\n\n## Term\nOne year.")
        headings = [c.heading for c in parser.split_clauses(doc)]
        self.assertIn("Payment", headings)
        self.assertIn("Term", headings)

    def test_paragraph_fallback(self):
        doc = parser.parse_document("First paragraph here.\n\nSecond paragraph here.")
        clauses = parser.split_clauses(doc)
        self.assertEqual(len(clauses), 2)

    def test_clause_indexes_sequential(self):
        doc = parser.parse_document(templates.get_template("nda"))
        clauses = parser.split_clauses(doc)
        self.assertEqual([c.index for c in clauses], list(range(len(clauses))))


class TestClassifier(unittest.TestCase):
    def test_payment(self):
        ctype, conf, _ = classify_text("Payment", "The client shall pay each invoice fee.")
        self.assertEqual(ctype, "payment")
        self.assertGreater(conf, 0)

    def test_confidentiality(self):
        ctype, _, _ = classify_text("", "Keep confidential information; non-disclosure applies.")
        self.assertEqual(ctype, "confidentiality")

    def test_governing_law(self):
        ctype, _, _ = classify_text("Governing Law", "Governed by the laws of Delaware; jurisdiction there.")
        self.assertEqual(ctype, "governing_law")

    def test_indemnity_beats_liability(self):
        ctype, _, _ = classify_text("Indemnity", "Party shall indemnify and hold harmless the other.")
        self.assertEqual(ctype, "indemnity")

    def test_general_fallback(self):
        ctype, conf, scores = classify_text("Misc", "The weather is pleasant today outside.")
        self.assertEqual(ctype, "general")
        self.assertEqual(conf, 0.0)

    def test_heading_weight(self):
        ctype, _, _ = classify_text("Termination", "This section ends things.")
        self.assertEqual(ctype, "termination")

    def test_type_counts(self):
        clauses = [Clause(0, "A", "x", "payment"), Clause(1, "B", "y", "payment"),
                   Clause(2, "C", "z", "term")]
        self.assertEqual(type_counts(clauses), {"payment": 2, "term": 1})


if __name__ == "__main__":
    unittest.main()
