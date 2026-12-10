-- IDENTIFIER() builds object names from strings. Pipe syntax (DBR 16.2+) reads top to bottom.
-- Placeholders __CATALOG__ and __SCHEMA__ are filled in by src/run_sql.py.

USE CATALOG __CATALOG__;
USE SCHEMA __SCHEMA__;

SELECT COUNT(*) AS customers
FROM IDENTIFIER('__CATALOG__.__SCHEMA__.customers');

FROM customers
|> WHERE churned IS NOT NULL
|> AGGREGATE COUNT(*) AS customers, AVG(churned) AS churn_rate GROUP BY contract_type
|> ORDER BY churn_rate DESC;
