"""Databricks task: run the data contract quality rules; fail the job if any rule fails."""

import sys
from pathlib import Path

from pyspark.sql import SparkSession


SRC_DIR = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--src_dir=")), None)
HERE = Path(SRC_DIR) if SRC_DIR else Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import base_parser, ensure_schema  # noqa: E402
from contract_checks import run_checks  # noqa: E402


def main() -> None:
    parser = base_parser("Run contract quality checks")
    parser.add_argument("--contracts_dir", required=True)
    args = parser.parse_args()
    spark = SparkSession.builder.getOrCreate()
    ensure_schema(spark, args.catalog, args.schema)

    def execute(sql: str):
        return spark.sql(sql).collect()[0][0]

    results = run_checks(execute, Path(args.contracts_dir))
    for desc, passed, value in results:
        print(f"{'PASS' if passed else 'FAIL'} {desc} (value={value})")
    failed = [r for r in results if not r[1]]
    if failed:
        raise SystemExit(f"{len(failed)} contract check(s) failed")
    print(f"all {len(results)} contract checks passed")


if __name__ == "__main__":
    main()
