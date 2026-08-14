from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
import webbrowser
from pathlib import Path

from . import __version__
from .core import LabError, run_demo
from .report import write_report


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dsh-lab",
        description="Run reproducible harness comparisons and generate a portable report.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo = subparsers.add_parser("demo", help="run the included Repo Fix baseline/candidate experiment")
    demo.add_argument(
        "--output-root",
        type=Path,
        default=Path(".dsh-lab"),
        help="directory for generated runs (default: .dsh-lab)",
    )
    demo.add_argument(
        "--artifacts",
        type=Path,
        help="explicit new or empty artifact directory; defaults to a unique run directory",
    )
    demo.add_argument(
        "--report",
        type=Path,
        default=Path("latest-report.html"),
        help="portable HTML report path (default: latest-report.html)",
    )
    demo.add_argument("--no-open", action="store_true", help="do not open the report in a browser")
    demo.add_argument("--json", action="store_true", help="print a machine-readable result")
    return parser


def _argv_with_default_command(argv: list[str] | None) -> list[str]:
    values = list(sys.argv[1:] if argv is None else argv)
    if not values:
        return ["demo"]
    if values[0] in {"demo", "-h", "--help", "--version"}:
        return values
    return ["demo", *values]


def _unique_artifact_dir(output_root: Path) -> Path:
    run_id = time.strftime("%Y%m%d-%H%M%S") + f"-{uuid.uuid4().hex[:6]}"
    return output_root / "runs" / run_id


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(_argv_with_default_command(argv))
    try:
        if args.command == "demo":
            artifacts = args.artifacts or _unique_artifact_dir(args.output_root)
            comparison = run_demo(artifacts)
            report = write_report(comparison, args.report.resolve())
            baseline, candidate = comparison["runs"]
            summary = {
                "baseline_passed": baseline["passed"],
                "candidate_passed": candidate["passed"],
                "report": str(report),
                "artifacts": str(artifacts.resolve()),
            }
            if args.json:
                print(json.dumps(summary, ensure_ascii=False))
            else:
                verdict = (
                    "Candidate verified · Baseline rejected"
                    if candidate["passed"] and not baseline["passed"]
                    else "Experiment completed"
                )
                print(f"✓ {verdict}")
                print(f"  Report:    {report}")
                print(f"  Artifacts: {artifacts.resolve()}")
            if not args.no_open and not args.json:
                webbrowser.open(report.as_uri())
            return 0
    except (LabError, OSError) as exc:
        print(f"dsh-lab: {exc}", file=sys.stderr)
        return 2
    return 1
