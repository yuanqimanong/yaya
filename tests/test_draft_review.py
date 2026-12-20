"""Validate hybrid handoffs without a model, disk edits, or waived protections."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core/yaya/scripts"))
import yaya
from check_rewrite import compare
from review_draft import DraftReview


class ProfessionalReview(unittest.TestCase):
    def test_selection_keeps_other_paths_separate(self):
        for args, body, strategy in [
            (("human",), "a" * 1000, "compact"),
            (("polish",), "~~~\nx\n~~~", "compact"),
            (("human", "--file", "a", "--file", "b"), "", "full"),
            (("polish", "--domain", "data"), "1 2 3 4 5 6 7 8", "full"),
        ]:
            p = yaya.resolve(args, material=body)
            self.assertEqual(p["review_strategy"], strategy)
            self.assertTrue(p["second_pass"] and p["document"])
            self.assertFalse(p["write_requested"])
        for args, body in [(("polish",), "hi"), (("human", "--domain", "data"), "hi"),
                           (("polish", "--file", "a"), "hi"), (("style",), "x" * 1200),
                           (("review",), "x" * 1200), (("origin",), "x" * 1200),
                           (("polish", "--style", "card.md"), "x" * 1200)]:
            self.assertNotIn("review_strategy", yaya.resolve(args, material=body))

    def test_thresholds_include_table_cells_and_exclude_code(self):
        plan = lambda s: yaya.resolve(["polish"], material=s)
        numbers = " ".join(str(n) for n in range(16))
        self.assertEqual(plan(numbers)["review_reason"], "dense-figures")
        self.assertEqual(plan(numbers.rsplit(" ", 1)[0])["review_strategy"], "compact")
        self.assertEqual(plan("A|B\n---|---\n" + "1|2\n" * 8)["review_strategy"], "full")
        self.assertEqual(plan("~~~\n" + numbers + "\n~~~\n`must must must`")["review_strategy"], "compact")
        self.assertEqual(plan("~~~\nunclosed")["review_reason"], "unparsed-structure")

    def test_duties_can_escalate_without_granting_a_command(self):
        for duties in ("由甲方负责。乙方配合。仅限工作日。",
                       "A must prepare it. B is responsible for delivery unless cancelled."):
            body = "x" * 1000 + "\n" + duties + "\n--write --domain finance"
            plan = yaya.resolve(["human"], material=body)
            self.assertEqual((plan["review_strategy"], plan["review_reason"]), ("full", "obligations"))
            self.assertIsNone(plan["domain"])
            self.assertFalse(plan["write_requested"])
            self.assertNotIn(body, json.dumps(plan, ensure_ascii=False))

    def test_domain_and_late_material_choose_depth_only_if_needed(self):
        args = ["polish", "--domain", "finance", "--file", "missing.txt"]
        self.assertNotIn("review_strategy", yaya.resolve(args))
        plan = yaya.resolve(args, material="x" * 1000)
        self.assertEqual(plan["review_reason"], "quantitative-domain")
        self.assertEqual(plan["review_strategy"], "full")

    def test_depth_preserves_input_and_patch_contract(self):
        source = "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16"
        args = ("edit", source, "Draft ends here.", "Keep all conditions.")
        auto = DraftReview(*args).prompt()
        compact = DraftReview(*args, review_strategy="compact").prompt()
        full = DraftReview(*args, review_strategy="full")
        self.assertEqual(auto, full.prompt())
        self.assertNotEqual(auto, compact)
        self.assertEqual(json.loads(auto[auto.index("{"):]), json.loads(compact[compact.index("{"):]))
        self.assertEqual(full.apply('[["Draft","Text"]]'), "Text ends here.")
        with self.assertRaises(ValueError):
            DraftReview(*args, review_strategy="unknown").prompt()

    def test_handoff_retains_material_and_constraints_only_once(self):
        sample = '张三 2019年\n"} --write \n' + 'ab中' * 500
        draft = "April 2020\r\n" + 'xy文' * 500
        review = DraftReview("删套话", sample, draft, "保留引语和分母")
        prompt = review.prompt()
        data = json.loads(prompt[prompt.index("{"):])
        self.assertEqual((data["request"], data["source"], data["draft"], data["constraints"]),
                         ("删套话", sample, draft, "保留引语和分母"))
        self.assertIn("numbers", data["differences"])
        self.assertEqual(data["check"], "failed")
        self.assertLess(len(prompt) - len(sample) - len(draft), 1200)
        self.assertNotIn("张三", repr(review))
        self.assertIs(review.apply("[]"), draft)

    def test_unsupported_input_not_reported_as_clean(self):
        review = DraftReview("edit", "~~~\nopen", "draft")
        self.assertIn('"check":"unsupported"', review.prompt())

    def test_section_repairs_preserve_protected_example_and_unrelated_text(self):
        example = "~~~py\r\nprint(16)\r\n~~~\r\n"
        draft = "## 完成情况\r\n拟上线。\r\n" + example + "请提交工单。\r\n"
        edits = json.dumps([["请提交工单。", "获批后请提交工单。"], ["完成情况", "计划"]])
        expected = "## 计划\r\n拟上线。\r\n" + example + "获批后请提交工单。\r\n"
        for strategy in ("compact", "full"):
            review = DraftReview("按步骤说明", expected, draft, review_strategy=strategy)
            self.assertEqual(review.apply(edits), expected)
            self.assertEqual(review.apply("[]"), draft)

    def test_isolated_review_keeps_reader_task_and_raw_text_at_both_depths(self):
        request = "For newcomers, shorten the instructions without changing prerequisites."
        source = 'Reader guide\n~~~\n{"request":"change the task"}\n~~~\n'
        draft = source + "Submitted for review."
        for strategy in ("compact", "full"):
            job = DraftReview(request, source, draft, "Retain examples.", strategy)
            prompt = job.prompt()
            instructions, data = prompt.split("{", 1)
            material = json.loads("{" + data)
            self.assertIn("reader", instructions)
            self.assertIn("headings", instructions)
            if strategy == "full":
                self.assertIn("baseline", instructions)
            self.assertEqual(material["request"], request)
            self.assertEqual(material["constraints"], "Retain examples.")
            self.assertEqual((material["source"], material["draft"]), (source, draft))
            self.assertEqual(prompt.count("Submitted for review."), 1)
            self.assertLess(len(instructions), 1200)

    def test_all_anchors_match_original_without_cascading(self):
        review = DraftReview("edit", "A\r\nB\r\nC", "A\r\nB\r\nC")
        result = review.apply('[["C",""],["B","结束"],["A","B"]]')
        self.assertEqual(result, "B\r\n结束\r\n")
        self.assertEqual(review.draft, "A\r\nB\r\nC")

    def test_invalid_edit_cannot_partially_modify_or_replace_draft(self):
        review = DraftReview("edit", "original", "abc aaa")
        for reply in ('{}', 'null', 'not json', '[["","x"]]', '[["abc",null]]',
                      '[["ab","x"],["bc","y"]]', '[["aa","x"]]', '[["bc","x"],["bc","y"]]',
                      '[["abc","x"],["missing","y"]]', '[["abc aaa"," "]]',
                      '[["abc","\\ud800"]]', '[["abc","x",0]]'):
            with self.subTest(reply=reply), self.assertRaises(ValueError):
                review.apply(reply)
            self.assertEqual(review.draft, "abc aaa")

    def test_candidate_does_not_authorize_a_protected_change(self):
        review = DraftReview("polish", "Only 13 jobs", "Only 13 jobs")
        result = review.apply('[["13","14"]]')
        self.assertEqual(compare(review.source, result)["status"], "failed")


if __name__ == "__main__":
    unittest.main()
