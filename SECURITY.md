# Security Policy

## Reporting a vulnerability

Please use GitHub private vulnerability reporting when available. Do not open a public issue containing credentials, private model transcripts, sandbox escapes, or sensitive workspace data.

## Credential handling

- Pass model credentials through environment variables or an external secret manager.
- Never store API keys in task specs, reports, trajectories, session logs, fixtures, or screenshots.
- Scan generated artifacts before sharing them.
- Revoke any credential accidentally pasted into an issue, pull request, chat, terminal transcript, or commit history.

## Sandbox boundary

Git worktrees provide reproducible state isolation, not a security boundary. Run untrusted agents and tools inside a disposable container or a configured DeepSeek Harness sandbox.
