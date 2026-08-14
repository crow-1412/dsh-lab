# Contributing to DSH Lab

Thanks for helping make harness experiments reproducible.

## Development setup

```bash
git clone https://github.com/crow-1412/dsh-lab.git
cd dsh-lab
python3 -m unittest discover -s tests -v
python3 demo.py --no-open
```

The core demo intentionally has no third-party Python dependencies.

## Good first contributions

- Add a deterministic verifier with a focused fixture.
- Contribute a small task pack with a stable world snapshot.
- Improve artifact portability or secret redaction.
- Add a DSH adapter without coupling the core protocol to one profile.
- Improve the single-file report while preserving offline use.

## Pull requests

Keep each pull request focused on one experiment variable or protocol change. Include:

- the problem being solved;
- the expected artifact or protocol change;
- a regression test;
- the command used to validate it;
- screenshots when the report UI changes.

Never commit API keys, session credentials, model transcripts containing private data, or generated `runs/` directories.
