# DSH Lab

**English** · [简体中文](README.zh-CN.md)

[![CI](https://github.com/crow-1412/dsh-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/crow-1412/dsh-lab/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/crow-1412/dsh-lab)](https://github.com/crow-1412/dsh-lab/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-153244.svg)](LICENSE)

> Reproducible, forkable, regression-ready experiments for DeepSeek Harness.

DeepSeek Harness makes the model, tools, skills, agent loop, memory, compaction, sandbox, and UI replaceable. DSH Lab answers the question that follows: **after replacing a harness component, how do you prove it is actually better?**

[Open the live example report](https://crow-1412.github.io/dsh-lab/) · [Inspect the sanitized real smoke test](real-smoke-result.json)

![DSH Lab experiment report](docs/assets/preview.png)

## What it does

- Pins tasks, constraints, and verifiers in a Task Spec.
- Forks runs from the same Git world snapshot.
- Changes one harness variable at a time.
- Verifies outcomes with tests, hidden contracts, path policies, and other deterministic evidence.
- Persists patches, trajectories, world locks, and harness locks.
- Produces a portable, offline, single-file HTML report.
- Exports failed runs as executable regression specs.

```mermaid
flowchart LR
    T["Task Spec"] --> W["World Snapshot"]
    W --> B["Baseline Harness"]
    W --> C["Candidate Harness"]
    B --> V["Deterministic Verifiers"]
    C --> V
    V --> R["Portable Report"]
    V --> G["Regression Spec"]
```

## Run it in 30 seconds

The keyless demo needs only Python 3.10+ and Git—no API key, Node.js, or third-party Python packages:

```bash
git clone https://github.com/crow-1412/dsh-lab.git
cd dsh-lab
python3 demo.py
```

On macOS, you can also double-click `run-demo.command`. DSH Lab will:

1. create a fresh isolated experiment directory;
2. run the Baseline and Candidate;
3. execute every verifier;
4. generate and open `latest-report.html`.

For explicit artifact paths, install the CLI:

```bash
python3 -m pip install -e .
dsh-lab demo --artifacts demo-artifacts --report report.html
```

## Example: green tests, fake fix

The included Repo Fix task requires a missing `value` key to fail while preserving an explicitly provided `null`.

| Evidence | Baseline | Candidate |
|---|---:|---:|
| Public tests | Pass | Pass |
| Hidden contract | Fail | Pass |
| Allowed paths `src/**` | Fail: edited tests | Pass |
| Final verdict | Rejected | Verified |

The Baseline makes the public suite green by changing the test. The Candidate fixes the implementation and satisfies every constraint. DSH Lab trusts verifiable outcomes, not the agent's self-reported success.

## Real DeepSeek Harness smoke test

An independent run was completed on 2026-08-14 with the official SDK and a real model endpoint:

| Field | Result |
|---|---|
| SDK / runtime | `0.1.0rc6` / `0.1.0rc6` |
| Model | `deepseek-v4-flash` |
| Duration | 16.257 seconds |
| Finish reason | `completed` |
| Root session events | 643 |
| Public tests | 3/3 passed |
| Hidden contract | Passed |
| Scope policy | Passed; only `src/parser.py` changed |
| Credential scan | 40 files, 0 exact matches, 0 key-like files |

See [`real-smoke-result.json`](real-smoke-result.json) for the sanitized structured result. The report's Baseline is a deterministic counterexample; the real DSH run confirms that an actual model can complete the Candidate path. A single smoke test is not a model ranking or a statistically significant benchmark.

## Artifact protocol

```text
demo-artifacts/
├── comparison.json
├── task.yaml
├── world.lock.json
└── runs/
    ├── baseline/
    │   ├── harness.lock.json
    │   ├── patch.diff
    │   ├── result.json
    │   └── trajectory.jsonl
    └── candidate/
        └── ...
```

`world.lock.json` is a prerequisite for promoting a failure to a regression. Without the initial commit, file tree, task, and runtime lock, an old session cannot be replayed reliably. v0.1 therefore promotes only runs started by the Lab with a captured initial state.

## Connecting a real DSH runtime

The deterministic demo proves the experiment protocol. A production adapter replaces only the execution stage:

```python
from deepseek_harness import DeepSeekHarness

with DeepSeekHarness(
    provider=variant.provider,
    model=variant.model,
    cwd=str(worktree),
    session_root=str(run_dir / "sessions"),
    cordis=str(variant.cordis),
) as harness:
    result = harness.run(task.issue, session_id=run_id)

# result.events / notifications -> trajectory.jsonl
# worktree diff                 -> patch.diff
# external commands + policies -> verifier result
```

A matrix can vary the system prompt, tools, skills, agent loop, memory, compaction, or approval policy. Independent tasks should always use separate workspaces and session IDs.

## Roadmap

- **v0.1:** Task Spec, Git snapshots, two-run matrix, deterministic verifiers, trajectory diff, portable report, regression export.
- **v0.2:** Production DSH SDK adapter, version locks, and model cost accounting.
- **v0.3:** Repeated runs, seeds, confidence intervals, and flaky-task detection.
- **v0.4:** GitHub Action, PR comments, badges, and an Eval Card schema.
- **v0.5:** Forkable Task Pack Registry.

Auto-optimizers, token-level time travel, plugin marketplaces, multi-agent swarms, and account systems are deliberately not first. The first goal is to make failures reproducible and changes regression-safe.

## Boundaries and security

- The deterministic demo validates the experiment method, not model capability.
- Real model evaluation needs repeated runs; one smoke test validates only the integration path.
- JSON is a subset of YAML 1.2, so v0.1 keeps the Task Spec dependency-free.
- Git worktrees isolate state; they are not a security boundary. Run untrusted agents in a disposable checkout, container, or configured DSH sandbox.
- Never commit API keys. See [SECURITY.md](SECURITY.md).

## Contributing

Task packs, deterministic verifiers, DSH adapters, and report improvements are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

[MIT](LICENSE)
