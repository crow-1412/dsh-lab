import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from dsh_lab.cli import main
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

    def test_quick_cli_can_run_twice_and_emit_json(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output_root = root / "lab-state"
            report = root / "latest.html"

            with patch("dsh_lab.cli.webbrowser.open") as browser_open:
                with redirect_stdout(io.StringIO()):
                    first = main(
                        [
                            "--no-open",
                            "--output-root",
                            str(output_root),
                            "--report",
                            str(report),
                        ]
                    )

                json_output = io.StringIO()
                with redirect_stdout(json_output):
                    second = main(
                        [
                            "--json",
                            "--output-root",
                            str(output_root),
                            "--report",
                            str(report),
                        ]
                    )

            self.assertEqual(first, 0)
            self.assertEqual(second, 0)
            self.assertTrue(report.is_file())
            self.assertEqual(len(list((output_root / "runs").iterdir())), 2)
            browser_open.assert_not_called()

            summary = json.loads(json_output.getvalue())
            self.assertFalse(summary["baseline_passed"])
            self.assertTrue(summary["candidate_passed"])
            self.assertEqual(Path(summary["report"]).resolve(), report.resolve())


if __name__ == "__main__":
    unittest.main()
