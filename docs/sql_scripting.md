# Multi-step SQL: scripting

**What it shows:** a check that runs as one block. The block tests whether the churn label has only the values 0 or 1. If it does, it saves a checked copy of the customers table. If not, it reports the problem.

## On Databricks

- File: `sql/04_sql_scripting.sql`. Job task: `sql_scripting`.
- Needs Databricks Runtime 16.3 or later.
- The whole `BEGIN … END` block is one statement. The job therefore runs it with `--single_statement`, so the runner does not split it on `;`.
- The file uses fully qualified names, because there is no `USE` statement inside the block.

```sql
BEGIN
  IF EXISTS (SELECT 1 FROM __CATALOG__.__SCHEMA__.customers WHERE churned NOT IN (0, 1)) THEN
    SELECT 'label check failed: churned must be 0 or 1' AS status;
  ELSE
    CREATE OR REPLACE TABLE __CATALOG__.__SCHEMA__.customers_checked AS
    SELECT * FROM __CATALOG__.__SCHEMA__.customers;
    SELECT 'label check passed' AS status;
  END IF;
END
```

## Locally (DuckDB)

Not implemented as scripting. The same rule runs as a data contract check in `local/quality_local.py`
(see [contract quality checks](contract_quality_checks.md)).

## Limits

- Check the exact `IF EXISTS` form against the scripting reference for your runtime. The docs confirm `IF` and `DECLARE`, and this file was not run on Databricks.
- Keep `;` out of comments inside the block as well as in the body, to avoid confusing the runner.

**Status:** Databricks only. Not run in this environment.
