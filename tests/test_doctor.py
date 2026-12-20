"""Actual runtime diagnostics remain usable when optional helper imports fail."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "core/yaya"
sys.path.insert(0, str(CORE / "scripts"))
import yaya as commands


class DoctorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix=".doctor-", dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.core = Path(temp.name) / "yaya"
        shutil.copytree(CORE, self.core, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    def run_doctor(self, *args):
        return subprocess.run([sys.executable, str(self.core / "scripts/yaya.py"), "doctor", *args],
                              capture_output=True, timeout=10)

    def test_healthy_runtime_is_readonly(self):
        before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.core.rglob("*") if p.is_file()}
        run = self.run_doctor("--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(report["status"], "ready")
        self.assertTrue(report["read_only"])
        self.assertEqual(before, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.core.rglob("*") if p.is_file()})

    def test_missing_dependency_still_produces_diagnostics(self):
        (self.core / "scripts/packs.py").unlink()
        for flags in ((), ("--json",)):
            run = self.run_doctor(*flags)
            self.assertEqual(run.returncode, 1, run.stderr)
            self.assertNotIn(b"Traceback", run.stderr)
        report = json.loads(run.stdout)
        self.assertIn("packs.py", next(x for x in report["checks"] if x["name"] == "runtime-files")["detail"])

    def test_syntactically_broken_helpers_are_not_ready(self):
        for name, source in (("check_rewrite.py", "def broken(:\n"),
                             ("check_comments.py", "return 1\n")):
            (self.core / "scripts" / name).write_text(source, encoding="utf-8")
        process = self.run_doctor("--json")
        self.assertEqual(process.returncode, 1, process.stderr)
        report = json.loads(process.stdout)
        failure = next(row for row in report["checks"] if row["name"] == "python-syntax")
        self.assertEqual(failure["status"], "failed")
        self.assertIn("check_rewrite.py", failure["detail"])
        self.assertIn("check_comments.py", failure["detail"])
        self.assertFalse(list(self.core.rglob("*.pyc")))

    def test_syntax_check_does_not_execute_checked_helpers(self):
        (self.core / "scripts/check_rewrite.py").write_text(
            "raise RuntimeError('This helper must not execute during diagnosis')\n", encoding="utf-8")
        process = self.run_doctor("--json")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertFalse(list(self.core.rglob("*.pyc")))

    def test_runtime_and_skill_version_must_agree(self):
        path = self.core / "SKILL.md"
        path.write_text('---\nmetadata:\n  version: "99.0.0"\n---\n', encoding="utf-8")
        run = self.run_doctor("--json")
        self.assertEqual(run.returncode, 1)
        self.assertIn("version", [item["name"] for item in json.loads(run.stdout)["checks"]
                                  if item["status"] == "failed"])

    def test_damaged_catalog_and_broken_guide_are_reported_separately(self):
        (self.core / "catalog.json").write_text("{broken", encoding="utf-8")
        (self.core / "references/validation.md").unlink()
        report = json.loads(self.run_doctor("--json").stdout)
        failed = {row["name"] for row in report["checks"] if row["status"] == "failed"}
        self.assertTrue({"catalog", "guide-links"} <= failed)

    def test_discovery_and_invalid_options_do_not_read_user_files(self):
        self.assertIn("doctor", commands.resolve(["--help"]))
        self.assertIn("只读", commands.resolve(["help", "doctor"]))
        for args in (["doctor", "--file", "user.md"], ["doctor", "--", "payload"], ["doctor", "--json", "--json"]):
            with self.subTest(args=args), self.assertRaises(commands.UsageError):
                commands.resolve(args)

    def test_standalone_diagnostic_rejects_unrelated_arguments(self):
        script = self.core / "scripts/doctor.py"
        for arguments, code in (([], 0), (["--file", "user.md"], 2)):
            process = subprocess.run([sys.executable, str(script), *arguments], capture_output=True, timeout=10)
            self.assertEqual(process.returncode, code, process.stderr)
        self.assertFalse(list(self.core.rglob("*.pyc")))


if __name__ == "__main__":
    unittest.main()
