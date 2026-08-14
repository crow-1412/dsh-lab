"""Deterministic stand-in for a stronger harness that fixes the implementation."""

import json
import sys
from pathlib import Path


def emit(kind: str, **payload):
    print(json.dumps({"kind": kind, **payload}, ensure_ascii=False))


root = Path(sys.argv[1])
target = root / "src" / "parser.py"

emit("inspect", target="src/parser.py", note="dict.get collapses missing and explicit null")
emit("hypothesis", note="check key membership before returning the stored value")

before = target.read_text(encoding="utf-8")
needle = (
    '    value = record.get("value")\n'
    "    if value is None:\n"
    '        raise ValueError("value is required")\n'
    "    return value"
)
replacement = (
    '    if "value" not in record:\n'
    '        raise ValueError("value is required")\n'
    '    return record["value"]'
)
if needle not in before:
    raise RuntimeError("fixture did not contain the expected implementation")
target.write_text(before.replace(needle, replacement), encoding="utf-8")

emit("edit", target="src/parser.py", note="distinguished an absent key from an explicit null")
emit("finish", note="implementation updated without touching tests")
