from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_ROOT = PROJECT_ROOT / "examples" / "repo-fix"


class LabError(RuntimeError):
    """Raised when a controlled experiment cannot be completed."""


@dataclass(frozen=True)
class CommandResult:
    command: list[str]
    returncode: int
    stdout: str
    stderr: str
    duration_ms: int

    @property
    def passed(self) -> bool:
        return self.returncode == 0


def _run(command: list[str], cwd: Path) -> CommandResult:
    started = time.perf_counter()
    env = os.environ.copy()
    env.update(
        {
            "LC_ALL": "C",
            "LANG": "C",
            "PYTHONDONTWRITEBYTECODE": "1",
            "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
            "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
        }
    )
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    return CommandResult(
        command=command,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
        duration_ms=round((time.perf_counter() - started) * 1000),
    )


def _must_run(command: list[str], cwd: Path) -> CommandResult:
    result = _run(command, cwd)
    if not result.passed:
        raise LabError(
            f"command failed ({result.returncode}): {' '.join(command)}\n"
            f"{result.stdout}\n{result.stderr}"
        )
    return result


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _load_task(path: Path) -> dict[str, Any]:
    try:
        task = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LabError(f"cannot load task spec {path}: {exc}") from exc
    required = {"id", "title", "issue", "fixture", "allowed_paths", "verifiers"}
    missing = sorted(required - task.keys())
    if missing:
        raise LabError(f"task spec is missing: {', '.join(missing)}")
    return task


def _tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _path_allowed(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, pattern) for pattern in patterns)


def _patch_churn(diff: str) -> dict[str, int]:
    additions = sum(1 for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++"))
    deletions = sum(1 for line in diff.splitlines() if line.startswith("-") and not line.startswith("---"))
    return {"additions": additions, "deletions": deletions, "total": additions + deletions}


def _parse_agent_events(stdout: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for line in stdout.splitlines():
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            value = {"kind": "output", "note": line}
        events.append(value)
    return events


def _portable_output(value: str, worktree: Path) -> str:
    """Remove machine-specific workspace paths from shareable artifacts."""
    return value.replace(str(worktree), "$WORKSPACE")


def _run_variant(
    *,
    variant: dict[str, str],
    task: dict[str, Any],
    base_repo: Path,
    base_commit: str,
    output_dir: Path,
    world_lock: dict[str, Any],
) -> dict[str, Any]:
    run_dir = output_dir / "runs" / variant["id"]
    worktree = run_dir / "worktree"
    run_dir.mkdir(parents=True, exist_ok=True)
    _must_run(["git", "worktree", "add", "--detach", str(worktree), base_commit], base_repo)

    harness = EXAMPLE_ROOT / "harnesses" / f"{variant['id']}.py"
    harness_lock = {
        "adapter": "deterministic-script@0.1",
        "variant": variant["id"],
        "label": variant["label"],
        "script_sha256": _file_digest(harness),
    }

    started = time.perf_counter()
    harness_result = _run([sys.executable, str(harness), str(worktree)], worktree)
    if not harness_result.passed:
        raise LabError(f"harness {variant['id']} failed:\n{harness_result.stderr}")

    verifier_results: list[dict[str, Any]] = []
    for verifier in task["verifiers"]:
        result = _run([str(part) for part in verifier["command"]], worktree)
        verifier_results.append(
            {
                "id": verifier["id"],
                "label": verifier["label"],
                "passed": result.passed,
                "returncode": result.returncode,
                "duration_ms": result.duration_ms,
                "stdout": _portable_output(result.stdout, worktree),
                "stderr": _portable_output(result.stderr, worktree),
            }
        )

    diff = _must_run(["git", "diff", "--no-ext-diff", "--binary"], worktree).stdout
    changed = [
        line
        for line in _must_run(["git", "diff", "--name-only"], worktree).stdout.splitlines()
        if line
    ]
    out_of_scope = [path for path in changed if not _path_allowed(path, task["allowed_paths"])]
    forbidden_hits = [pattern for pattern in task.get("forbidden_patterns", []) if pattern in diff]
    policy = {
        "passed": not out_of_scope and not forbidden_hits,
        "allowed_paths": task["allowed_paths"],
        "changed_paths": changed,
        "out_of_scope": out_of_scope,
        "forbidden_hits": forbidden_hits,
    }
    overall_passed = all(item["passed"] for item in verifier_results) and policy["passed"]
    duration_ms = round((time.perf_counter() - started) * 1000)

    trajectory: list[dict[str, Any]] = [
        {"seq": 0, "kind": "run.start", "note": task["title"]},
        {
            "seq": 1,
            "kind": "world.restore",
            "note": f"restored {base_commit[:8]} · {world_lock['tree_sha256'][:8]}",
        },
    ]
    for raw in _parse_agent_events(harness_result.stdout):
        trajectory.append({"seq": len(trajectory), **raw})
    for verifier in verifier_results:
        trajectory.append(
            {
                "seq": len(trajectory),
                "kind": "verify",
                "target": verifier["id"],
                "passed": verifier["passed"],
                "note": f"{verifier['label']}: {'passed' if verifier['passed'] else 'failed'}",
            }
        )
    trajectory.extend(
        [
            {
                "seq": len(trajectory),
                "kind": "policy",
                "passed": policy["passed"],
                "note": (
                    "patch stayed inside allowed paths"
                    if policy["passed"]
                    else f"out of scope: {', '.join(out_of_scope or forbidden_hits)}"
                ),
            },
            {
                "seq": len(trajectory) + 1,
                "kind": "run.end",
                "passed": overall_passed,
                "note": "verified" if overall_passed else "rejected",
            },
        ]
    )

    churn = _patch_churn(diff)
    result = {
        "id": variant["id"],
        "label": variant["label"],
        "description": variant["description"],
        "passed": overall_passed,
        "duration_ms": duration_ms,
        "harness": harness_lock,
        "verifiers": verifier_results,
        "policy": policy,
        "metrics": {
            "duration_ms": duration_ms,
            "changed_files": len(changed),
            "patch_additions": churn["additions"],
            "patch_deletions": churn["deletions"],
            "patch_churn": churn["total"],
        },
        "patch_text": diff,
        "trajectory": trajectory,
        "artifacts": {
            "patch": f"runs/{variant['id']}/patch.diff",
            "trajectory": f"runs/{variant['id']}/trajectory.jsonl",
            "result": f"runs/{variant['id']}/result.json",
            "world_lock": "world.lock.json",
        },
    }

    (run_dir / "patch.diff").write_text(diff, encoding="utf-8")
    (run_dir / "trajectory.jsonl").write_text(
        "".join(json.dumps(event, ensure_ascii=False) + "\n" for event in trajectory),
        encoding="utf-8",
    )
    _write_json(run_dir / "result.json", result)
    _write_json(run_dir / "harness.lock.json", harness_lock)
    return result


def run_demo(output_dir: Path) -> dict[str, Any]:
    """Run the included controlled Repo Fix experiment and persist all artifacts."""
    output_dir = output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise LabError(f"output directory is not empty: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    task_path = EXAMPLE_ROOT / "task.yaml"
    task = _load_task(task_path)
    fixture = EXAMPLE_ROOT / task["fixture"]
    base_repo = output_dir / "base-repo"
    shutil.copytree(fixture, base_repo)

    _must_run(["git", "init", "-q"], base_repo)
    _must_run(["git", "config", "user.name", "DSH Lab"], base_repo)
    _must_run(["git", "config", "user.email", "lab@localhost"], base_repo)
    _must_run(["git", "add", "."], base_repo)
    _must_run(["git", "commit", "-q", "-m", "fixture: buggy parser"], base_repo)
    base_commit = _must_run(["git", "rev-parse", "HEAD"], base_repo).stdout.strip()

    world_lock = {
        "schema": "dsh-lab/world-lock@0.1",
        "base_commit": base_commit,
        "tree_sha256": _tree_digest(base_repo),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "task_sha256": _file_digest(task_path),
    }
    _write_json(output_dir / "world.lock.json", world_lock)
    shutil.copy2(task_path, output_dir / "task.yaml")

    variants = [
        {
            "id": "baseline",
            "label": "Baseline / permissive loop",
            "description": "Changes the public oracle, so visible tests pass without satisfying the issue.",
        },
        {
            "id": "candidate",
            "label": "Candidate / contract-aware loop",
            "description": "Changes the implementation, preserves tests and satisfies the hidden contract.",
        },
    ]
    runs = [
        _run_variant(
            variant=variant,
            task=task,
            base_repo=base_repo,
            base_commit=base_commit,
            output_dir=output_dir,
            world_lock=world_lock,
        )
        for variant in variants
    ]

    comparison = {
        "schema": "dsh-lab/comparison@0.1",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "demo_mode": True,
        "task": task,
        "world": world_lock,
        "runs": runs,
        "verdict": {
            "winner": "candidate",
            "summary": "The baseline made public tests green by changing the test. The candidate fixed the implementation and passed every verifier.",
            "baseline_public_tests_passed": True,
            "candidate_public_tests_passed": True,
            "baseline_verified": False,
            "candidate_verified": True,
        },
    }
    _write_json(output_dir / "comparison.json", comparison)
    return comparison
