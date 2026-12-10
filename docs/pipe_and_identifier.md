# Readable queries: pipe syntax and IDENTIFIER()

**What it shows:** two ways to write SQL that reads top to bottom, and to build table names from strings.

- **Pipe syntax** (`|>`) lets each step of a query sit on its own line, in the order the data flows.
- **`IDENTIFIER()`** turns a string into a table or column name, so the same script can point at another catalog or schema.

The example counts customers, then shows churn rate by contract type, sorted from highest to lowest.

## On Databricks

- File: `sql/03_pipe_and_identifier.sql`. Job task: `pipe_and_identifier`.
- Needs Databricks Runtime 16.2 or later.
- The table name comes from the placeholders `__CATALOG__` and `__SCHEMA__`, which the job fills in.

```sql
SELECT COUNT(*) AS customers
FROM IDENTIFIER('__CATALOG__.__SCHEMA__.customers');

FROM customers
|> WHERE churned IS NOT NULL
|> AGGREGATE COUNT(*) AS customers, AVG(churned) AS churn_rate GROUP BY contract_type
|> ORDER BY churn_rate DESC;
```

## Locally (DuckDB)

- File: `local/sql/03_pipe_and_identifier.sql`.
- DuckDB has no `|>` operator, so the same result is written as a normal `SELECT … GROUP BY`.
- `IDENTIFIER()` is not needed locally, because the table is named directly.

## Limits

- Pipe syntax is only valid on the Databricks side. Do not copy it to the local file; a test checks this.
- `IDENTIFIER()` is safe for names that come from your own config. Do not build names from user input.

**Status:** runs locally. Not run on Databricks in this environment.
