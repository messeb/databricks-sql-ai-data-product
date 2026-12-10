# Reusable SQL functions (UDFs)

**What it shows:** how to put a rule or a piece of logic into a function once, and call it from any query, view or job.
The example has two:

- `churn_risk_bucket(tenure, charges, support_calls)` returns `high`, `medium` or `low`.
- `normalize_ticket_text(text)` lowercases text and collapses whitespace. It is written in Python.

On the sample data, the `high` bucket has a churn rate of about 53%, `medium` about 19% and `low` about 5%.

## On Databricks

- File: `sql/02_sql_udfs.sql`. Job task: `sql_udfs`.
- `churn_risk_bucket` is a SQL function in Unity Catalog. It is governed like a table, so other people can call it with the right access.
- `normalize_ticket_text` is a Python function in Unity Catalog, declared with `LANGUAGE PYTHON`.
- The file creates `customer_risk_buckets` and `support_tickets_normalized` from these functions.

```sql
CREATE OR REPLACE FUNCTION churn_risk_bucket(tenure_months INT, monthly_charges DOUBLE, support_calls INT)
RETURNS STRING
RETURN CASE
  WHEN tenure_months < 6 OR support_calls >= 5 THEN 'high'
  WHEN tenure_months < 24 OR monthly_charges > 100 THEN 'medium'
  ELSE 'low'
END;
```

## Locally (DuckDB)

- File: `local/sql/02_sql_udfs.sql`.
- `churn_risk_bucket` is a DuckDB macro with the same rules.
- `normalize_ticket_text` is a Python function registered on the connection in `local/ai_functions.py`.

## Limits

- Keep the rules in the function identical on both sides, or the two results will differ. The local file says so in a comment.
- A Unity Catalog Python function used inside a view can fail on classic SQL warehouses. Serverless compute is the safe choice.
- Python table functions (UDTF) are not part of this example.

**Status:** runs locally. Not run on Databricks in this environment.
