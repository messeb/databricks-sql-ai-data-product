"""Run the whole local variant: SQL AI -> LLM drafts -> churn ML, into ./ai_examples.duckdb.

    uv run python run_all.py

Optional LLM: export LLM_BASE_URL=http://localhost:11434/v1 LLM_MODEL=llama3.2   (Ollama)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import llm_reply_drafts  # noqa: E402
import ml_churn  # noqa: E402
import quality_local  # noqa: E402
import similar_local  # noqa: E402
from ai_functions import llm_configured, register  # noqa: E402

DATA = HERE.parent / "data"


def load_env(path: Path) -> None:
    """Load KEY=VALUE lines from local/.env into os.environ. Existing variables win."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())
DB_PATH = HERE / "ai_examples.duckdb"


def load_tables(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(f"CREATE OR REPLACE TABLE customers AS SELECT * FROM read_csv_auto('{DATA / 'customers.csv'}')")
    con.execute(
        f"CREATE OR REPLACE TABLE support_tickets AS SELECT * FROM read_csv_auto('{DATA / 'support_tickets.csv'}')"
    )
    print("loaded customers and support_tickets")


def run_sql_file(con: duckdb.DuckDBPyConnection, path: Path) -> None:
    # Drop comment lines BEFORE splitting, so a ';' inside a comment cannot break a statement.
    text = "\n".join(l for l in path.read_text().splitlines() if not l.strip().startswith("--"))
    for body in (s.strip() for s in text.split(";")):
        if not body:
            continue
        if body.upper().startswith("SELECT"):  # only preview SELECTs, not CREATE TABLE
            con.sql(body).show(max_width=120)
        else:
            con.execute(body)
    print(f"executed {path.name}")


def main() -> None:
    load_env(HERE / ".env")
    print("LLM mode:", "endpoint from LLM_BASE_URL" if llm_configured() else "offline fallback (no LLM_BASE_URL)")
    con = duckdb.connect(str(DB_PATH))
    load_tables(con)
    register(con)

    print("\n== 1. SQL AI functions ==")
    run_sql_file(con, HERE / "sql" / "01_ai_functions.sql")

    print("\n== 1b. SQL UDFs, pipe syntax and linear forecast ==")
    for f in ["02_sql_udfs.sql", "03_pipe_and_identifier.sql", "05_linear_forecast.sql"]:
        run_sql_file(con, HERE / "sql" / f)

    print("\n== 1c. Similar tickets (TF-IDF) and contract quality checks ==")
    similar_local.run(con)
    quality_local.run(con)

    print("\n== 2. LLM reply drafts ==")
    llm_reply_drafts.run(con)

    print("\n== 3. Churn ML (scikit-learn) ==")
    ml_churn.run(con)

    con.close()
    print(f"\nDone. Inspect with: duckdb {DB_PATH}")


if __name__ == "__main__":
    main()
