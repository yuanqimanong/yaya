"""Check offline evaluation inputs and bookkeeping, without judging model output."""
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "evals"))
import review
import yaya


class EditorialCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(Path(review.__file__).with_name("cases.json").read_text(encoding="utf-8"))
        cls.extended = json.loads(Path(review.__file__).with_name("extended.json").read_text(encoding="utf-8"))

    def test_requests_are_routable_and_withhold_review_criteria(self):
        cases = self.cases + self.extended
        rows = review.requests(cases)
        self.assertTrue(rows)
        self.assertEqual(len(rows), len({row["id"] for row in rows}))
        for row, case in zip(rows, cases):
            self.assertEqual(set(row), {"id", "request", "input"})
            self.assertTrue(row["input"] and case["checks"])
            if row["request"].startswith("yaya "):
                plan = yaya.resolve(shlex.split(row["request"].split(" -- ")[0]))
                self.assertEqual(plan["status"], "planned")
                self.assertFalse(plan["write_requested"])

    def test_long_documents_and_style_cases_are_a_separate_suite(self):
        def export(*args):
            proc = subprocess.run([sys.executable, review.__file__, *args], capture_output=True, timeout=10)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)

        self.assertEqual(len(self.cases), 24)
        self.assertEqual(export(), review.requests(self.cases))
        self.assertEqual(export("--suite", "extended"), review.requests(self.extended))
        docs = [c for c in self.extended if c.get("origin")]
        self.assertEqual({c["language"] for c in docs}, {"zh-Hans", "en"})
        self.assertTrue(all(len(c["input"]) > 2000 and "\n\n" in c["input"] for c in docs))
        self.assertEqual({c["language"] for c in self.extended if c.get("voice")}, {"zh-Hans", "en"})
        row = {"meaning": True, "task": True, "voice": True}
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "ratings.json"
            p.write_text(json.dumps({"VOICE-EN": row}), encoding="utf-8")
            summary = export("--suite", "extended", "--case", "VOICE-EN", "--ratings", str(p))
            self.assertEqual(summary["metrics"]["voice"], {"rated": 1, "yes": 1})
            self.assertEqual(summary["total"], 1)
        with self.assertRaises(ValueError):
            review.summarize(self.cases, {"VOICE-EN": row})

    def test_unrated_items_are_explicit_and_controls_have_separate_denominators(self):
        row = {"meaning": True, "task": True, "voice": True, "overedited": False, "preference": "tie"}
        summary = review.summarize(self.cases, {"DIR13": row})
        self.assertEqual(summary["rated"], 1)
        self.assertEqual(len(summary["missing"]), len(self.cases) - 1)
        self.assertEqual(summary["metrics"]["overedited"], {"rated": 1, "yes": 0})
        self.assertEqual(summary["preference"], {"tie": 1})
        for invalid in ({"unknown": row}, {"DIR13": {}}, {"DIR13": {**row, "meaning": 1}},
                        {"DIR13": {**row, "preference": "unsure"}}):
            with self.assertRaises(ValueError):
                review.summarize(self.cases, invalid)

    def test_cli_reports_partial_reviews_and_rejects_duplicate_ratings(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ratings.json"
            for raw, code in (("{}", 1), ('{"DIR01": {}, "DIR01": {}}', 2),
                              ('{"DIR01": {"meaning": true, "task": false}}', 0)):
                path.write_text(raw, encoding="utf-8")
                proc = subprocess.run([sys.executable, review.__file__, "--case", "DIR01", "--ratings", str(path)],
                                      capture_output=True, timeout=10)
                self.assertEqual(proc.returncode, code, proc.stderr)
                if code == 0:
                    self.assertEqual(json.loads(proc.stdout)["metrics"]["task"]["yes"], 0)
