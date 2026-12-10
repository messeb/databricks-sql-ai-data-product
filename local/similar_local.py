"""Local similar tickets (same core as src/similarity_core.py, shared via sys.path)."""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from similarity_core import top_similar  # noqa: E402


def run(con: duckdb.DuckDBPyConnection) -> None:
    tickets = con.execute("SELECT ticket_id, text FROM support_tickets").df()
    result = top_similar(tickets, k=3)
    con.register("similar_df", result)
    con.execute("CREATE OR REPLACE TABLE similar_tickets AS SELECT * FROM similar_df")
    print(f"wrote {len(result)} rows to similar_tickets")
