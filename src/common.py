"""Small helpers shared by the Databricks job scripts."""

from __future__ import annotations

import argparse


def base_parser(description: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--catalog", default="workspace")
    p.add_argument("--schema", default="ai_examples")
    # Passed by every job task; the task uses it to find the other src/ modules (see the boot block).
    p.add_argument("--src_dir", default=None)
    return p


def ensure_schema(spark, catalog: str, schema: str) -> None:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")
    spark.sql(f"USE CATALOG {catalog}")
    spark.sql(f"USE SCHEMA {schema}")
