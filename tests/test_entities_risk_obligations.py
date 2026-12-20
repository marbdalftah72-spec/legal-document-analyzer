import unittest

from legal_document_analyzer import risk_engine
from legal_document_analyzer.entity_extractor import extract_entities, unique_values
from legal_document_analyzer.models import Clause
from legal_document_analyzer.obligations import (
    extract_from_clause, obligations_by_actor, negative_obligations)


def kinds(text):
    return extract_entities(text)


class TestEntities(unittest.TestCase):
    def test_long_date_normalized(self):
        ents = kinds("Signed on March 1, 2026 by both parties.")
        dates = [e for e in ents if e.kind == "date"]
        self.assertEqual(dates[0].normalized, "2026-03-01")

    def test_iso_date(self):
        ents = kinds("Effective 2026-12-20.")
        self.assertIn("2026-12-20", [e.normalized for e in ents if e.kind == "date"])

    def test_slash_date(self):
        ents = kinds("Due 03/15/2026.")
        self.assertIn("2026-03-15", [e.normalized for e in ents if e.kind == "date"])

    def test_money(self):
        ents = kinds("Fee is $12,500.00 per month.")
        money = [e for e in ents if e.kind == "money"]
        self.assertTrue(money)
        self.assertEqual(money[0].normalized, "12500.00")

    def test_percent_and_email_and_url(self):
        ents = kinds("Rate 2.5% — mail legal@example.com or https://example.com/x")
        found = {e.kind for e in ents}
        self.assertTrue({"percent", "email", "url"} <= found)

    def test_party(self):
        ents = kinds("Between Northwind Traders LLC and Blue Peak Consulting Inc. today.")
        parties = unique_values(ents, "party")
        self.assertTrue(any("Northwind" in p for p in parties))

    def test_defined_term(self):
        ents = kinds('"Confidential Information" means private data.')
        self.assertIn("Confidential Information", unique_values(ents, "defined_term"))

    def test_duration(self):
        ents = kinds("Within 30 days and 12 months.")
        self.assertEqual(len([e for e in ents if e.kind == "duration"]), 2)

    def test_unique_values_dedupes(self):
        ents = kinds("$100 and $100 and $200")
        self.assertEqual(unique_values(ents, "money"), ["$100", "$200"])


class TestRisk(unittest.TestCase):
    def clause(self, text):
        return Clause(index=0, heading="H", text=text)

    def test_unlimited_liability_critical(self):
        findings = risk_engine.scan_clause(self.clause("Liability shall be unlimited liability here."))
        self.assertTrue(any(f.severity == "critical" for f in findings))

    def test_auto_renewal(self):
        findings = risk_engine.scan_clause(self.clause("This agreement automatically renews yearly."))
        self.assertIn("auto-renewal", [f.rule_id for f in findings])

    def test_no_risk_clean_text(self):
        findings = risk_engine.scan_clause(self.clause("The parties met for coffee and talked."))
        self.assertEqual(findings, [])

    def test_custom_keyword(self):
        findings = risk_engine.scan_clause(self.clause("A most favoured clause applies."),
                                           {"most favoured": 12})
        self.assertEqual(findings[0].score, 12)

    def test_score_bounds(self):
        findings = risk_engine.scan_clauses([
            self.clause("unlimited liability and personal guarantee and indemnify"),
            Clause(1, "H", "liquidated damages penalty of $5; non-compete applies"),
        ])
        score = risk_engine.document_risk_score(findings)
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 100)

    def test_empty_score_zero(self):
        self.assertEqual(risk_engine.document_risk_score([]), 0.0)

    def test_risk_levels(self):
        self.assertEqual(risk_engine.risk_level(90), "high")
        self.assertEqual(risk_engine.risk_level(50), "medium")
        self.assertEqual(risk_engine.risk_level(10), "low")


class TestObligations(unittest.TestCase):
    def test_shall_obligation_with_deadline(self):
        clause = Clause(0, "Payment", "The Client shall pay the invoice within 30 days.")
        obs = extract_from_clause(clause)
        self.assertEqual(len(obs), 1)
        self.assertEqual(obs[0].actor, "The Client")
        self.assertIn("30 days", obs[0].deadline)

    def test_negative_obligation(self):
        clause = Clause(0, "Conf", "The Provider shall not disclose private data.")
        obs = extract_from_clause(clause)
        self.assertEqual(len(negative_obligations(obs)), 1)

    def test_grouping(self):
        clause = Clause(0, "H", "The Client shall pay fees. The Client must provide records. "
                                "The Provider will deliver reports.")
        grouped = obligations_by_actor(extract_from_clause(clause))
        self.assertEqual(len(grouped["The Client"]), 2)

    def test_no_obligation(self):
        clause = Clause(0, "H", "This document describes the background of the deal.")
        self.assertEqual(extract_from_clause(clause), [])


if __name__ == "__main__":
    unittest.main()
