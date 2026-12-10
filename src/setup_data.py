"""Load the synthetic CSVs from the bundle into Unity Catalog Delta tables.

Tables created: customers, support_tickets.
"""

import sys
from pathlib import Path

import pandas as pd
from pyspark.sql import SparkSession

SRC_DIR = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--src_dir=")), None)
HERE = Path(SRC_DIR) if SRC_DIR else Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import base_parser, ensure_schema  # noqa: E402


def main() -> None:
    parser = base_parser("Load example CSVs into Delta tables")
    parser.add_argument("--data_dir", required=True)
    args = parser.parse_args()

    spark = SparkSession.builder.getOrCreate()
    ensure_schema(spark, args.catalog, args.schema)

    data_dir = Path(args.data_dir)
    for name in ["customers", "support_tickets"]:
        pdf = pd.read_csv(data_dir / f"{name}.csv")
        table = f"{args.catalog}.{args.schema}.{name}"
        spark.createDataFrame(pdf).write.mode("overwrite").saveAsTable(table)
        print(f"loaded {len(pdf)} rows into {table}")


if __name__ == "__main__":
    main()
