"""LLM example through the Databricks SDK (OpenAI-style chat call against a serving endpoint).

Picks the most negative tickets from support_tickets_ai and asks the LLM to draft a reply.
Writes support_reply_drafts.
"""

import sys
from pathlib import Path

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import ChatMessage, ChatMessageRole
from pyspark.sql import SparkSession

SRC_DIR = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--src_dir=")), None)
HERE = Path(SRC_DIR) if SRC_DIR else Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import base_parser, ensure_schema  # noqa: E402

SYSTEM_PROMPT = (
    "You are a friendly customer support agent. Draft a short reply (max 4 sentences). "
    "Do not promise refunds or dates you cannot verify."
)


def main() -> None:
    parser = base_parser("Draft support replies with an LLM")
    parser.add_argument("--llm_endpoint", required=True)
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    spark = SparkSession.builder.getOrCreate()
    ensure_schema(spark, args.catalog, args.schema)
    w = WorkspaceClient()

    tickets = (
        spark.table("support_tickets_ai")
        .filter("sentiment IN ('negative', 'mixed')")
        .orderBy("ticket_id")
        .limit(args.limit)
        .collect()
    )

    rows = []
    for t in tickets:
        resp = w.serving_endpoints.query(
            name=args.llm_endpoint,
            messages=[
                ChatMessage(role=ChatMessageRole.SYSTEM, content=SYSTEM_PROMPT),
                ChatMessage(role=ChatMessageRole.USER, content=t["text"]),
            ],
            max_tokens=200,
            temperature=0.2,
        )
        draft = resp.choices[0].message.content
        rows.append((t["ticket_id"], t["category"], t["text"], draft))
        print(f"[{t['ticket_id']}] {draft}")

    out = spark.createDataFrame(rows, "ticket_id string, category string, text string, draft string")
    out.write.mode("overwrite").saveAsTable(f"{args.catalog}.{args.schema}.support_reply_drafts")
    print(f"wrote {len(rows)} drafts")


if __name__ == "__main__":
    main()
