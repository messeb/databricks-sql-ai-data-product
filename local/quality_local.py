"""Local contract quality checks (same rules as src/quality_checks.py, shared via sys.path)."""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from contract_checks import run_checks  # noqa: E402


def run(con: duckdb.DuckDBPyConnection) -> None:
    results = run_checks(lambda q: con.execute(q).fetchall()[0][0], ROOT / "contracts")
    for desc, passed, value in results:
        print(f"{'PASS' if passed else 'FAIL'} {desc} (value={value})")
    failed = [r for r in results if not r[1]]
    if failed:
        raise SystemExit(f"{len(failed)} contract check(s) failed")
