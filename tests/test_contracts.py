"""Contract tests: check the data contracts and the product descriptor stay consistent.

Run: uv run --with pyyaml --with pytest pytest tests -q
These check structure and cross-references only. They do not validate against the official ODCS/ODPS JSON schemas.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"
ALLOWED_STATUS = {"proposed", "draft", "active", "deprecated", "retired"}
SEMVER = re.compile(r"\d+\.\d+\.\d+")


def load(name: str) -> dict:
    return yaml.safe_load((CONTRACTS / name).read_text())


CONTRACT_FILES = ["customers.odcs.yaml", "support_tickets.odcs.yaml"]


def test_contracts_have_required_fields():
    for f in CONTRACT_FILES:
        c = load(f)
        for key in ["apiVersion", "kind", "id", "version", "status", "name", "owner", "schema"]:
            assert key in c, f"{f} is missing {key}"
        assert c["kind"] == "DataContract", f
        assert c["status"] in ALLOWED_STATUS, f


def test_versions_are_semver_strings():
    for f in CONTRACT_FILES + ["churn-data-product.odps.yaml"]:
        assert SEMVER.fullmatch(str(load(f)["version"])), f"{f} version is not SemVer"


def test_primary_keys_are_declared():
    for f in CONTRACT_FILES:
        for table in load(f)["schema"]:
            keys = [p for p in table["properties"] if p.get("primaryKey")]
            assert len(keys) == 1, f"{f}:{table['name']} needs exactly one primary key"


def test_customers_contract_matches_csv_columns():
    import csv

    with (ROOT / "data" / "customers.csv").open() as fh:
        csv_cols = next(csv.reader(fh))
    contract_cols = [p["name"] for p in load("customers.odcs.yaml")["schema"][0]["properties"]]
    assert contract_cols == csv_cols


def test_product_references_existing_contracts():
    product = load("churn-data-product.odps.yaml")
    assert product["kind"] == "DataProduct"
    by_id = {load(f)["id"]: load(f) for f in CONTRACT_FILES}
    for port in product["outputPorts"]:
        assert port["contractId"] in by_id, f"unknown contractId {port['contractId']}"
        assert port["version"] == by_id[port["contractId"]]["version"], (
            f"port {port['name']} pins {port['version']}, contract is {by_id[port['contractId']]['version']}"
        )
