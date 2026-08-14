import json
import tempfile
import unittest
from pathlib import Path

from dsh_lab.core import run_demo
from dsh_lab.report import write_report


class DemoExperimentTests(unittest.TestCase):
    def test_demo_rejects_oracle_edit_and_accepts_source_fix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            comparison = run_demo(root / "artifacts")
            report = write_report(comparison, root / "report.html")

            baseline, candidate = comparison["runs"]
            self.assertFalse(baseline["passed"])
            self.assertTrue(candidate["passed"])
            self.assertEqual(baseline["policy"]["out_of_scope"], ["tests/test_parser.py"])
            self.assertFalse(
                next(item for item in baseline["verifiers"] if item["id"] == "hidden-contract")["passed"]
            )
            self.assertTrue(
                next(item for item in candidate["verifiers"] if item["id"] == "hidden-contract")["passed"]
            )
            self.assertIn("src/parser.py", candidate["patch_text"])
            self.assertTrue(report.is_file())
            self.assertIn("DSH LAB", report.read_text(encoding="utf-8"))

            persisted = json.loads((root / "artifacts" / "comparison.json").read_text(encoding="utf-8"))
            self.assertEqual(persisted["verdict"]["winner"], "candidate")


if __name__ == "__main__":
    unittest.main()
