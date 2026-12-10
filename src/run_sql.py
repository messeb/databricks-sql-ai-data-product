"""Run a .sql file on serverless compute, substituting catalog/schema/endpoint placeholders.

Modes:
  default            split on ';' and run each statement (comment lines are dropped first)
  --single_statement run the whole file as ONE statement (needed for SQL scripting BEGIN...END)
  --optional         log and continue if the file fails (for preview features such as ai_forecast)
"""

import sys
from pathlib import Path

from pyspark.sql import SparkSession

SRC_DIR = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--src_dir=")), None)
HERE = Path(SRC_DIR) if SRC_DIR else Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import base_parser  # noqa: E402


def main() -> None:
    parser = base_parser("Run a SQL file with placeholders")
    parser.add_argument("--file", required=True)
    parser.add_argument("--llm_endpoint", required=True)
    parser.add_argument("--single_statement", action="store_true")
    parser.add_argument("--optional", action="store_true")
    args = parser.parse_args()

    sql = Path(args.file).read_text()
    sql = (
        sql.replace("__CATALOG__", args.catalog)
        .replace("__SCHEMA__", args.schema)
        .replace("__LLM_ENDPOINT__", args.llm_endpoint)
    )
    # Drop comment lines BEFORE splitting, so a ';' inside a comment cannot break a statement.
    sql = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))

    spark = SparkSession.builder.getOrCreate()
    if args.single_statement:
        statements = [sql.strip().rstrip(";")]
    else:
        statements = [s.strip() for s in sql.split(";") if s.strip()]

    try:
        for stmt in statements:
            result = spark.sql(stmt)
            if result.schema.fields:  # SELECT: show a preview in the job output
                result.show(truncate=80)
    except Exception as exc:  # noqa: BLE001 - we re-raise unless --optional
        if not args.optional:
            raise
        # Spark appends the JVM stack trace to the message; the first line is the reason.
        reason = str(exc).splitlines()[0] if str(exc) else type(exc).__name__
        print(f"WARNING: optional step {args.file} skipped: {reason}")
        return
    print(f"executed {len(statements)} statement(s) from {args.file}")


if __name__ == "__main__":
    main()
