from __future__ import annotations

import argparse
import time
import webbrowser
from pathlib import Path

from dsh_lab.core import LabError, run_demo
from dsh_lab.report import write_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="运行 DSH Lab 极简示例并打开结果。")
    parser.add_argument("--no-open", action="store_true", help="生成报告后不打开浏览器")
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parent
    run_id = time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns() % 1_000_000:06d}"
    artifacts = root / "runs" / run_id
    report = root / "latest-report.html"
    try:
        comparison = run_demo(artifacts)
        write_report(comparison, report)
    except LabError as exc:
        print(f"运行失败：{exc}")
        return 2
    baseline, candidate = comparison["runs"]
    print(f"Baseline：{'通过' if baseline['passed'] else '拒绝'}")
    print(f"Candidate：{'通过' if candidate['passed'] else '拒绝'}")
    print(f"报告：{report}")
    if not args.no_open:
        webbrowser.open(report.as_uri())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
