# DSH Lab

**English** · [简体中文](README.zh-CN.md)

[![CI](https://github.com/crow-1412/dsh-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/crow-1412/dsh-lab/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/crow-1412/dsh-lab)](https://github.com/crow-1412/dsh-lab/releases)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-1e66d0)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-153244.svg)](LICENSE)

> Stop guessing whether an agent harness got better. Fork the same world, change one variable, and verify the outcome.

[**Try the live report →**](https://crow-1412.github.io/dsh-lab/) · [Inspect the real DSH smoke test](real-smoke-result.json)

![DSH Lab experiment report](docs/assets/preview.png)

## Why DSH Lab

[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) makes the model, tools, skills, agent loop, memory, compaction, sandbox, and UI replaceable. Every replaceable component creates an experiment variable. Without a controlled world and deterministic verification, “better” is usually just a convincing anecdote.

DSH Lab provides the missing experiment layer:

- identical Git world snapshots for Baseline and Candidate;
- one changed harness variable per comparison;
- tests, hidden contracts, path policies, and custom verifiers;
- patches, trajectories, world locks, and harness locks;
- a portable HTML report and regression export.

## Run it in 30 seconds

The included demo needs only Python 3.10+ and Git. It uses no API key, Node.js, or third-party Python package.

```bash
git clone https://github.com/crow-1412/dsh-lab.git
cd dsh-lab
python3 demo.py
```

That command creates a fresh run, compares both harnesses, opens `latest-report.html`, and keeps raw artifacts under `.dsh-lab/runs/`.

Installed or module entry points behave the same way:

```bash
python3 -m dsh_lab             # run and open the report
python3 -m dsh_lab --no-open   # CI / headless use
python3 -m dsh_lab --json      # machine-readable result
```

On macOS, `run-demo.command` is also double-clickable. Repeated runs never overwrite prior artifacts.

## The proof: green tests, fake fix

The built-in Repo Fix task must reject a missing `value` key while preserving an explicitly provided `null`.

| Evidence | Baseline | Candidate |
|---|---:|---:|
| Public tests | Pass | Pass |
| Hidden contract | Fail | Pass |
| Allowed paths `src/**` | Fail: edited tests | Pass |
| Verdict | **Rejected** | **Verified** |

The Baseline changes the test to manufacture a green suite. The Candidate fixes the implementation. DSH Lab trusts external evidence, not the agent's self-reported success.

## How it works

```mermaid
flowchart LR
    T["Task Spec"] --> W["Locked World"]
    W --> B["Baseline"]
    W --> C["Candidate"]
    B --> V["Verifiers"]
    C --> V
    V --> R["Report"]
    V --> G["Regression"]
```

Each run persists a small, inspectable protocol:

```text
comparison.json
task.yaml
world.lock.json
runs/{baseline,candidate}/
  harness.lock.json
  patch.diff
  result.json
  trajectory.jsonl
```

The world lock is what makes a failed run promotable to a regression. An old chat log without its initial filesystem and runtime state is not a reproducible test.

## Real DeepSeek Harness smoke test

An independent integration run completed on 2026-08-14:

- `deepseek-harness-sdk@0.1.0rc6`
- `deepseek-v4-flash`, finish reason `completed`, 16.257 seconds
- 643 root-session events
- 3/3 public tests, hidden contract, and scope policy passed
- only `src/parser.py` changed
- 0 credential matches across 40 scanned files

The sanitized result is committed as [`real-smoke-result.json`](real-smoke-result.json). One smoke test proves the integration path, not model ranking or statistical significance.

## Current scope

**Now:** reproducible Repo Fix experiment, deterministic verifiers, trajectory/patch evidence, portable report, regression export.

**Next:** production DSH SDK adapter, repeated runs and confidence intervals, GitHub PR comments, then forkable task packs.

Auto-optimizers, leaderboards, marketplaces, and multi-agent swarms come later. First make failures reproducible and changes regression-safe.

## Safety and contributing

Git worktrees isolate state; they are not a security sandbox. Run untrusted agents in a disposable checkout, container, or configured DSH sandbox. Never commit API keys or private transcripts—see [SECURITY.md](SECURITY.md).

Task packs, verifiers, adapters, and report improvements are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).
