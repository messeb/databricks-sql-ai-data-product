-- Unity Catalog functions: a SQL UDF and a Python UDF, governed like tables.
-- Placeholders __CATALOG__ and __SCHEMA__ are filled in by src/run_sql.py.
-- Keep ';' out of comments and bodies: statements are split on ';'.

USE CATALOG __CATALOG__;
USE SCHEMA __SCHEMA__;

-- SQL UDF: a heuristic churn risk bucket. Same rules as local/sql/02_sql_udfs.sql.
CREATE OR REPLACE FUNCTION churn_risk_bucket(tenure_months INT, monthly_charges DOUBLE, support_calls INT)
RETURNS STRING
COMMENT 'Heuristic churn risk bucket: high, medium or low.'
RETURN CASE
  WHEN tenure_months < 6 OR support_calls >= 5 THEN 'high'
  WHEN tenure_months < 24 OR monthly_charges > 100 THEN 'medium'
  ELSE 'low'
END;

CREATE OR REPLACE TABLE customer_risk_buckets AS
SELECT
  customer_id,
  churned,
  churn_risk_bucket(tenure_months, monthly_charges, support_calls) AS risk_bucket
FROM customers;

-- Python UDF: normalise ticket text before matching or search.
CREATE OR REPLACE FUNCTION normalize_ticket_text(text STRING)
RETURNS STRING
LANGUAGE PYTHON
COMMENT 'Lowercase and collapse whitespace.'
AS $$
import re
if text is None:
    return None
return re.sub(r"\s+", " ", text).strip().lower()
$$;

CREATE OR REPLACE TABLE support_tickets_normalized AS
SELECT ticket_id, normalize_ticket_text(text) AS text_normalized
FROM support_tickets;

SELECT risk_bucket, COUNT(*) AS customers, AVG(churned) AS churn_rate
FROM customer_risk_buckets
GROUP BY risk_bucket
ORDER BY churn_rate DESC;
