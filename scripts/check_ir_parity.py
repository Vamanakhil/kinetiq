#!/usr/bin/env python3
"""Content IR parity check (CI).

Validates shared fixtures with BOTH the Python (kt_sdk) and TypeScript
(@kinetiq/content-ir) schemas so they never drift.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures" / "ir"

sys.path.insert(0, str(ROOT / "packages" / "py" / "kinetiq-sdk"))
from kt_sdk.content_ir import ContentIR  # noqa: E402


def check_python() -> int:
    errors = 0
    for path in sorted((FIXTURES / "valid").glob("*.json")):
        try:
            ContentIR.model_validate_json(path.read_text())
            print(f"[py ] ok    {path.name}")
        except Exception as exc:  # noqa: BLE001
            print(f"[py ] FAIL  {path.name}: {exc}")
            errors += 1
    for path in sorted((FIXTURES / "invalid").glob("*.json")):
        try:
            ContentIR.model_validate_json(path.read_text())
            print(f"[py ] FAIL  {path.name}: expected rejection, but it parsed")
            errors += 1
        except Exception:
            print(f"[py ] ok    {path.name} (rejected)")
    return errors


def check_typescript() -> int:
    proc = subprocess.run(
        ["bun", "run", str(ROOT / "scripts" / "ir-parity.ts")],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, file=sys.stderr)
    return 0 if proc.returncode == 0 else 1


def main() -> int:
    py_errors = check_python()
    ts_errors = check_typescript()
    total = py_errors + ts_errors
    if total:
        print(f"\nIR parity check failed ({total} error(s))", file=sys.stderr)
        return 1
    print("\nIR parity check passed (Python + TypeScript agree)")
    return 0


if __name__ == "__main__":
    sys.exit(main())