-- Local stand-in for ai_forecast: a linear trend fitted to daily ticket volume (DuckDB regr_* functions).
-- This is NOT the Databricks forecasting model. It only shows the same input and output shape.

CREATE OR REPLACE TABLE ticket_volume_daily AS
SELECT CAST(created_at AS DATE) AS ds, COUNT(*) AS tickets
FROM support_tickets
GROUP BY 1;

CREATE OR REPLACE TABLE ticket_volume_forecast AS
WITH origin AS (SELECT MIN(ds) AS d0, MAX(ds) AS last_day FROM ticket_volume_daily),
base AS (
  SELECT DATE_DIFF('day', origin.d0, v.ds) AS t, v.tickets
  FROM ticket_volume_daily v, origin
),
fit AS (
  SELECT regr_slope(tickets, t) AS a, regr_intercept(tickets, t) AS b FROM base
),
future AS (
  SELECT CAST(g AS DATE) AS ds
  FROM generate_series(DATE '2026-11-01', DATE '2026-12-31', INTERVAL 1 DAY) AS s(g), origin
  WHERE CAST(g AS DATE) > origin.last_day
)
SELECT f.ds, GREATEST(0, fit.b + fit.a * DATE_DIFF('day', origin.d0, f.ds)) AS tickets_forecast
FROM future f, fit, origin
ORDER BY f.ds;
