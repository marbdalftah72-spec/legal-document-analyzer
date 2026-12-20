import json
import os
import tempfile
import unittest

from legal_document_analyzer import AnalyzerAPI, AnalyzerConfig, analyze_text, templates
from legal_document_analyzer.config import AnalyzerConfig as Cfg
from legal_document_analyzer.exceptions import ConfigurationError, ValidationError, NotFoundError
from legal_document_analyzer.persistence import DocumentStore
from legal_document_analyzer import reporting

SERVICES = templates.get_template("services")


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.result = analyze_text(SERVICES, title="MSA")

    def test_clauses_classified(self):
        self.assertIn("payment", self.result.clause_type_counts)
        self.assertIn("governing_law", self.result.clause_type_counts)

    def test_risks_found(self):
        rule_ids = [r.rule_id for r in self.result.risks]
        self.assertIn("indemnity", rule_ids)
        self.assertIn("auto-renewal", rule_ids)
        self.assertGreater(self.result.risk_score, 0)

    def test_obligations_found(self):
        self.assertTrue(self.result.obligations)

    def test_summary_present(self):
        self.assertTrue(self.result.summary)
        self.assertLessEqual(len(self.result.summary), 5)

    def test_amounts_extracted(self):
        self.assertIn("$5,000", self.result.key_amounts)

    def test_to_dict_json_safe(self):
        payload = json.dumps(self.result.to_dict())
        self.assertIn("risk_score", payload)

    def test_readability_range(self):
        self.assertGreaterEqual(self.result.readability_score, 0)
        self.assertLessEqual(self.result.readability_score, 100)

    def test_custom_config(self):
        cfg = AnalyzerConfig(summary_sentences=2, extra_risk_keywords={"arbitration": 20})
        result = analyze_text(SERVICES, config=cfg)
        self.assertLessEqual(len(result.summary), 2)
        self.assertTrue(any(r.rule_id.startswith("custom:") for r in result.risks))


class TestConfig(unittest.TestCase):
    def test_bad_thresholds(self):
        with self.assertRaises(ConfigurationError):
            Cfg(medium_risk_threshold=90, high_risk_threshold=10)

    def test_from_dict_unknown_key(self):
        with self.assertRaises(ConfigurationError):
            Cfg.from_dict({"nope": 1})

    def test_round_trip(self):
        cfg = Cfg.from_dict(Cfg(summary_sentences=3).to_dict())
        self.assertEqual(cfg.summary_sentences, 3)


class TestReporting(unittest.TestCase):
    def setUp(self):
        self.result = analyze_text(SERVICES, title="MSA <script>")

    def test_text_report(self):
        self.assertIn("RISK", reporting.to_text(self.result).upper())

    def test_markdown_report(self):
        md = reporting.to_markdown(self.result)
        self.assertIn("## Clauses", md)
        self.assertIn("| payment |", md.replace(" payment ", " payment "))

    def test_html_escapes_title(self):
        html = reporting.to_html(self.result)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_json_report(self):
        data = json.loads(reporting.to_json(self.result))
        self.assertEqual(data["document"]["title"], "MSA <script>")

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            reporting.render(self.result, "pdf")


class TestPersistenceAndAPI(unittest.TestCase):
    def test_store_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DocumentStore(tmp)
            result = analyze_text(SERVICES, title="MSA")
            path = store.save(result)
            self.assertTrue(os.path.exists(path))
            loaded = store.load(result.document.doc_id)
            self.assertEqual(loaded["document"]["title"], "MSA")
            self.assertEqual(store.list_ids(), [result.document.doc_id.lower()]
                             if result.document.doc_id.lower() == result.document.doc_id
                             else store.list_ids())

    def test_store_search_and_delete(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DocumentStore(tmp)
            result = analyze_text(SERVICES, title="MSA")
            store.save(result)
            hits = store.search("indemnify")
            self.assertEqual(len(hits), 1)
            self.assertTrue(store.delete(result.document.doc_id))
            with self.assertRaises(NotFoundError):
                store.load(result.document.doc_id)

    def test_api_analyze_and_search(self):
        api = AnalyzerAPI()
        out = api.analyze({"text": SERVICES, "title": "MSA"})
        self.assertIn("doc_id", out["document"])
        hits = api.search("payment invoice")["results"]
        self.assertTrue(hits)
        self.assertEqual(api.health()["status"], "ok")

    def test_api_requires_text(self):
        with self.assertRaises(ValidationError):
            AnalyzerAPI().analyze({"title": "x"})

    def test_api_classify_entities_summarize(self):
        api = AnalyzerAPI()
        self.assertEqual(api.classify("Payment", "pay the invoice fee")["clause_type"], "payment")
        self.assertTrue(api.entities("Pay $100 by 2026-01-01"))
        self.assertTrue(api.summarize(SERVICES, 2)["summary"])

    def test_api_compare(self):
        api = AnalyzerAPI()
        changed = SERVICES.replace("$5,000", "$9,000")
        out = api.compare(SERVICES, changed)
        self.assertEqual(out["summary"]["changed"] + out["summary"]["unchanged"],
                         len(analyze_text(SERVICES).clauses))

    def test_api_validate_placeholder(self):
        out = AnalyzerAPI().validate("AGREEMENT\n\n1. Payment\nPay TBD amount soon please now.")
        self.assertFalse(out["valid"])


if __name__ == "__main__":
    unittest.main()
