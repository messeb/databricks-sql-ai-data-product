# Data contract quality checks

**What it shows:** how quality rules live next to the data. The rules are written in the data contracts in `contracts/`.
Each rule is a SQL query and a limit. The example has two rules on the customers table: tenure must be between 0 and 120
months, and the churn label must be 0 or 1. Each rule passes when its count is at or below its limit.

## How it works

`src/contract_checks.py` reads every `*.odcs.yaml` file and collects the rules. It takes a function that runs a SQL query
and returns one value. That keeps the rule logic in one place, and each platform only supplies the query function.

## On Databricks

- File: `src/quality_checks.py`. Job task: `contract_quality_checks`, which runs after the SQL tasks.
- The contracts folder is part of the bundle and is passed to the task with `--contracts_dir`.
- The task prints PASS or FAIL for each rule and **fails the job** if any rule fails. That is the point: bad data should stop the pipeline.

## Locally (DuckDB)

- File: `local/quality_local.py`. It runs the same rules against the DuckDB table.
- The local run prints the result and exits with an error if a rule fails.

## Limits

- The rules are only as good as the queries in the contracts. Add more rules as you learn about the data.
- The tests in `tests/test_examples.py` check that a broken row is caught.

**Status:** runs locally. Databricks task not run in this environment.
