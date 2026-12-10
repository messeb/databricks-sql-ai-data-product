-- Local equivalent of the Databricks pipe syntax example. DuckDB has no |> operator, so this is plain SQL.
-- IDENTIFIER() is not needed locally: table names are used directly.

SELECT COUNT(*) AS customers FROM customers;

SELECT contract_type, COUNT(*) AS customers, AVG(churned) AS churn_rate
FROM customers
WHERE churned IS NOT NULL
GROUP BY contract_type
ORDER BY churn_rate DESC;
