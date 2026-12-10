"""LLM example: draft replies for the most negative tickets (local equivalent of llm_reply_drafts.py)."""

from __future__ import annotations

import duckdb

from ai_functions import llm_complete, llm_configured

SYSTEM_PROMPT = (
    "You are a friendly customer support agent. Draft a short reply (max 4 sentences). "
    "Do not promise refunds or dates you cannot verify."
)


def run(con: duckdb.DuckDBPyConnection, limit: int = 5) -> None:
    rows = con.sql(
        f"""
        SELECT ticket_id, category, text FROM support_tickets_ai
        WHERE sentiment IN ('negative', 'mixed')
        ORDER BY ticket_id LIMIT {int(limit)}
        """
    ).fetchall()

    drafts = []
    for ticket_id, category, text in rows:
        draft = llm_complete(f"{SYSTEM_PROMPT}\n\nCustomer message: {text}")
        drafts.append((ticket_id, category, text, draft))
        print(f"[{ticket_id}] {draft}")

    con.execute("CREATE OR REPLACE TABLE support_reply_drafts (ticket_id VARCHAR, category VARCHAR, text VARCHAR, draft VARCHAR)")
    con.executemany("INSERT INTO support_reply_drafts VALUES (?, ?, ?, ?)", drafts)
    mode = "LLM endpoint" if llm_configured() else "offline fallback (set LLM_BASE_URL for a real model)"
    print(f"wrote {len(drafts)} drafts via {mode}")
