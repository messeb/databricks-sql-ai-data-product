-- Same logic as sql/02_sql_udfs.sql (Databricks). Local differences: a DuckDB macro instead of a
-- Unity Catalog SQL function, and normalize_ticket_text is a Python UDF registered in ai_functions.py.

CREATE OR REPLACE MACRO churn_risk_bucket(tenure_months, monthly_charges, support_calls) AS (
  CASE
    WHEN tenure_months < 6 OR support_calls >= 5 THEN 'high'
    WHEN tenure_months < 24 OR monthly_charges > 100 THEN 'medium'
    ELSE 'low'
  END
);

CREATE OR REPLACE TABLE customer_risk_buckets AS
SELECT
  customer_id,
  churned,
  churn_risk_bucket(tenure_months, monthly_charges, support_calls) AS risk_bucket
FROM customers;

CREATE OR REPLACE TABLE support_tickets_normalized AS
SELECT ticket_id, normalize_ticket_text(text) AS text_normalized
FROM support_tickets;

SELECT risk_bucket, COUNT(*) AS customers, AVG(churned) AS churn_rate
FROM customer_risk_buckets
GROUP BY risk_bucket
ORDER BY churn_rate DESC;
