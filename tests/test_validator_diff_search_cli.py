import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from legal_document_analyzer import analyze_text, cli, templates
from legal_document_analyzer.diff import compare_clauses
from legal_document_analyzer.models import Clause
from legal_document_analyzer.search import ClauseIndex
from legal_document_analyzer.summarizer import summarize, keyword_summary
from legal_document_analyzer.tokenizer import tokenize, ngrams, token_frequencies
from legal_document_analyzer.utils import slugify, split_sentences, jaccard, readability

SERVICES = templates.get_template("services")


class TestValidator(unittest.TestCase):
    def codes(self, text):
        return [i.code for i in analyze_text(text).issues]

    def test_missing_clauses_flagged(self):
        self.assertIn("missing-clause", self.codes("SHORT DOC\n\nHello there friend."))

    def test_placeholder_flagged(self):
        text = SERVICES + "\n\n9. Extra\nAmount: [insert amount] TBD."
        self.assertIn("placeholder", self.codes(text))

    def test_unbalanced_quotes(self):
        text = SERVICES + '\n\n9. Extra\nHe said "hello and left the room quickly today.'
        self.assertIn("unbalanced-quotes", self.codes(text))

    def test_complete_doc_fewer_issues(self):
        self.assertNotIn("missing-clause", self.codes(SERVICES))


class TestDiffSearchSummarize(unittest.TestCase):
    def test_diff_added_removed(self):
        old = [Clause(0, "Payment", "Pay the fee monthly on time always.")]
        new = [Clause(0, "Payment", "Pay the fee monthly on time always."),
               Clause(1, "Notice", "Send written notice by email to the office.")]
        out = compare_clauses(old, new)
        self.assertEqual(out["summary"]["added"], 1)
        self.assertEqual(out["summary"]["unchanged"], 1)
        self.assertEqual(compare_clauses(new, old)["summary"]["removed"], 1)

    def test_index_search_ranks(self):
        index = ClauseIndex().add_document(analyze_text(SERVICES, title="MSA"))
        hits = index.search("confidential disclosure")
        self.assertTrue(hits)
        self.assertIn("score", hits[0])

    def test_index_empty_query(self):
        index = ClauseIndex().add_document(analyze_text(SERVICES))
        self.assertEqual(index.search(""), [])

    def test_summarize_limit(self):
        self.assertLessEqual(len(summarize(SERVICES, 2)), 2)

    def test_keywords(self):
        self.assertTrue(keyword_summary(SERVICES, 5))


class TestUtilsTokenizer(unittest.TestCase):
    def test_slugify(self):
        self.assertEqual(slugify("My Contract (Final)!"), "my-contract-final")

    def test_split_sentences_abbrev(self):
        sents = split_sentences("Acme Inc. shall pay. The Client agrees.")
        self.assertEqual(len(sents), 2)

    def test_jaccard(self):
        self.assertEqual(jaccard("pay the fee", "pay the fee"), 1.0)
        self.assertLess(jaccard("pay fee", "private data"), 0.5)

    def test_readability_simple_text(self):
        self.assertGreater(readability("The cat sat. The dog ran fast."), 50)

    def test_tokenize_kinds(self):
        kinds = {t.kind for t in tokenize("Pay $100 at 5% to a@b.com")}
        self.assertTrue({"money", "percent", "email"} <= kinds)

    def test_ngrams_and_freq(self):
        self.assertIn("governing law", ngrams("the governing law applies", 2))
        self.assertGreaterEqual(token_frequencies("fee fee payment")["fee"], 2)


class TestCLI(unittest.TestCase):
    def run_cli(self, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(argv)
        return code, buf.getvalue()

    def test_templates_command(self):
        code, out = self.run_cli(["templates"])
        self.assertEqual(code, 0)
        self.assertIn("services", out)

    def test_analyze_template_json(self):
        code, out = self.run_cli(["analyze", "--template", "nda", "--format", "json"])
        self.assertEqual(code, 0)
        self.assertIn("risk_score", json.loads(out))

    def test_analyze_file_and_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "c.txt")
            with open(path, "w") as fh:
                fh.write(SERVICES)
            store = os.path.join(tmp, "store")
            code, out = self.run_cli(["analyze", path, "--store", store])
            self.assertEqual(code, 0)
            self.assertIn("LEGAL DOCUMENT ANALYSIS", out)
            code, out = self.run_cli(["search", store, "indemnify"])
            self.assertEqual(code, 0)
            self.assertTrue(json.loads(out))

    def test_validate_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "c.txt")
            with open(path, "w") as fh:
                fh.write("DOC\n\n1. Payment\nPay TBD now please today friend.")
            code, _ = self.run_cli(["validate", path])
            self.assertEqual(code, 1)

    def test_compare_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = os.path.join(tmp, "a.txt"), os.path.join(tmp, "b.txt")
            with open(a, "w") as fh:
                fh.write(SERVICES)
            with open(b, "w") as fh:
                fh.write(SERVICES.replace("$5,000", "$7,500"))
            code, out = self.run_cli(["compare", a, b])
            self.assertEqual(code, 0)
            self.assertIn("summary", json.loads(out))

    def test_health_command(self):
        code, out = self.run_cli(["health"])
        self.assertEqual(json.loads(out)["status"], "ok")


if __name__ == "__main__":
    unittest.main()
