"""Tests for the shared, pure-Python parts of the examples. Run with the deps listed in CI."""

import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from contract_checks import run_checks  # noqa: E402
from similarity_core import top_similar  # noqa: E402


def test_similarity_returns_k_neighbors_without_self():
    tickets = pd.DataFrame(
        {"ticket_id": ["a", "b", "c", "d"], "text": ["refund my invoice", "refund the invoice", "app crashes", "crash on export"]}
    )
    out = top_similar(tickets, k=2)
    assert len(out) == 4 * 2
    assert not (out["ticket_id"] == out["neighbor_id"]).any()
    # The closest neighbour of a billing ticket is the other billing ticket.
    best = out[(out.ticket_id == "a") & (out["rank"] == 1)]["neighbor_id"].item()
    assert best == "b"


def test_contract_quality_rules_pass_on_sample_data():
    con = duckdb.connect()
    con.execute(f"CREATE TABLE customers AS SELECT * FROM read_csv_auto('{ROOT / 'data' / 'customers.csv'}')")
    results = run_checks(lambda q: con.execute(q).fetchall()[0][0], ROOT / "contracts")
    assert results, "expected at least one quality rule"
    assert all(passed for _, passed, _ in results)


def test_contract_check_detects_violation():
    con = duckdb.connect()
    con.execute("CREATE TABLE customers AS SELECT 5 AS tenure_months, 1 AS churned")
    con.execute("INSERT INTO customers VALUES (-1, 2)")  # violates tenure >= 0 and label in {0,1}
    results = run_checks(lambda q: con.execute(q).fetchall()[0][0], ROOT / "contracts")
    assert not all(passed for _, passed, _ in results)


def test_sql_files_have_placeholders_and_no_local_pipe_syntax():
    for f in (ROOT / "sql").glob("*.sql"):
        assert "__CATALOG__" in f.read_text() or "__LLM_ENDPOINT__" in f.read_text() or f.name.startswith("00"), f
    for f in (ROOT / "local" / "sql").glob("*.sql"):
        code = "\n".join(l for l in f.read_text().splitlines() if not l.strip().startswith("--"))
        assert "|>" not in code, f"local SQL must be plain DuckDB SQL: {f.name}"
