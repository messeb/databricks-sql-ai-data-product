"""Databricks task: write the top-3 similar tickets per ticket to a Delta table."""

import sys
from pathlib import Path

from pyspark.sql import SparkSession


SRC_DIR = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--src_dir=")), None)
HERE = Path(SRC_DIR) if SRC_DIR else Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import base_parser, ensure_schema  # noqa: E402
from similarity_core import top_similar  # noqa: E402


def main() -> None:
    args = base_parser("Similar support tickets").parse_args()
    spark = SparkSession.builder.getOrCreate()
    ensure_schema(spark, args.catalog, args.schema)
    tickets = spark.table("support_tickets").select("ticket_id", "text").toPandas()
    result = top_similar(tickets, k=3)
    spark.createDataFrame(result).write.mode("overwrite").saveAsTable(f"{args.catalog}.{args.schema}.similar_tickets")
    print(f"wrote {len(result)} similarity rows")


if __name__ == "__main__":
    main()
