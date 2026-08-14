# Changelog

All notable changes to DSH Lab are documented here.

## [0.1.1] - 2026-08-15

### Changed

- Made `dsh-lab`, `python -m dsh_lab`, and `demo.py` share one zero-configuration flow.
- Generate a unique artifact directory for every run while refreshing one `latest-report.html`.
- Open the report by default, with `--no-open` for CI and `--json` for automation.
- Reworked both READMEs around the value proposition, quick start, and verifiable evidence.

### Fixed

- Repeated quick-start runs no longer collide with an existing artifact directory.
- Normalized macOS temporary paths in CLI integration tests.

## [0.1.0] - 2026-08-14

### Added

- JSON-compatible Task Spec and deterministic verifiers.
- Reproducible Git world snapshots and isolated worktree forks.
- Baseline/candidate matrix runner.
- Patch, trajectory, world lock, harness lock, and comparison artifacts.
- Portable single-file HTML report with regression export.
- Keyless Repo Fix demonstration.
- Sanitized real DeepSeek Harness `0.1.0rc6` smoke-test result.
- English and Simplified Chinese documentation.
