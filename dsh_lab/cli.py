from __future__ import annotations

import argparse
import sys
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
        "--artifacts",
        type=Path,
        default=Path("demo-artifacts"),
        help="new or empty directory for run artifacts (default: demo-artifacts)",
    )
    demo.add_argument(
        "--report",
        type=Path,
        default=Path("dsh-lab-demo.html"),
        help="portable HTML report path (default: dsh-lab-demo.html)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "demo":
            comparison = run_demo(args.artifacts)
            report = write_report(comparison, args.report.resolve())
            baseline, candidate = comparison["runs"]
            print(f"baseline:  {'PASS' if baseline['passed'] else 'FAIL'}")
            print(f"candidate: {'PASS' if candidate['passed'] else 'FAIL'}")
            print(f"report:    {report}")
            print(f"artifacts: {args.artifacts.resolve()}")
            return 0
    except LabError as exc:
        print(f"dsh-lab: {exc}", file=sys.stderr)
        return 2
    return 1
