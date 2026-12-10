# Data product: how this repo applies Building Data Products

This repository is a small data product. It follows the principles of *Building Data Products* (Jean-Georges Perrin, O'Reilly early release, targets ODCS v3.2.0 and ODPS v1.1.0).

| Principle | Where it shows up here |
|---|---|
| A data product is artifacts + contract + metadata + ownership | `databricks.yml` and `src/` (artifacts), `contracts/*.odcs.yaml` (contracts), `contracts/churn-data-product.odps.yaml` (descriptor with owner and team) |
| The contract is the promise and source of truth | Output columns and types are in `contracts/`. `tests/test_contracts.py` checks them against the CSV and the product ports. |
| Lifecycle statuses | `proposed`, `draft`, `active`, `deprecated`, `retired`. Both products start at `draft`: consumers should not depend on them yet. |
| SemVer for changes | See `CONTRIBUTING.md`. Each output has its own contract version; the product version changes when a port changes. |
| Automation proposes, humans approve the irreversible | CI checks and tests run automatically. Contract status changes, major versions and merges need a maintainer (`CODEOWNERS`). The Databricks job never changes a contract. |
| Trust the architecture, not the payload | The SQL AI outputs (sentiment, category, drafts) are model outputs. Their contracts say so in `limitations`, and they are stored as tables so runs can be audited. |
| Brownfield first | The inputs are synthetic CSVs that stand in for source systems. `inputPorts` is empty on purpose; add upstream contracts when real sources exist. |

## Not covered yet

- Sidecar endpoints (control, observability, discovery) and Data QoS metrics
- Official ODCS/ODPS JSON schema validation (the tests check structure and cross-references only)
- A marketplace entry or MCP exposure
