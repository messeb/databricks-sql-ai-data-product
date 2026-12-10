"""Run the quality rules declared in the data contracts (contracts/*.odcs.yaml).

Pure Python: it takes an `execute(sql) -> scalar` callable, so the same rules run on Databricks
(spark.sql) and locally (DuckDB). A rule passes when its query result is <= mustBeLessOrEqualTo.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

import yaml


def load_rules(contracts_dir: Path) -> list[dict]:
    rules = []
    for path in sorted(contracts_dir.glob("*.odcs.yaml")):
        contract = yaml.safe_load(path.read_text())
        for table in contract.get("schema", []):
            for prop in table.get("properties", []):
                for rule in prop.get("quality", []) or []:
                    rules.append({"contract": contract["id"], "column": prop["name"], **rule})
    return rules


def run_checks(execute: Callable[[str], object], contracts_dir: Path) -> list[tuple[str, bool, object]]:
    """Return (description, passed, value) per rule. Raises nothing; failures are reported."""
    results = []
    for rule in load_rules(contracts_dir):
        value = execute(rule["query"])
        limit = rule.get("mustBeLessOrEqualTo", 0)
        results.append((f"{rule['contract']}.{rule['column']}: {rule['description']}", value <= limit, value))
    return results
