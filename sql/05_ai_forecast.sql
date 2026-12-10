-- ai_forecast (Databricks, preview): forecast daily support ticket volume.
-- Needs a Pro or Serverless SQL warehouse. Version 2 needs the "AI Forecast V2" preview enabled by an admin.
-- Run with --optional in the job so a missing preview does not fail the whole job.
-- Placeholders __CATALOG__ and __SCHEMA__ are filled in by src/run_sql.py.

USE CATALOG __CATALOG__;
USE SCHEMA __SCHEMA__;

CREATE OR REPLACE TABLE ticket_volume_daily AS
SELECT CAST(created_at AS DATE) AS ds, COUNT(*) AS tickets
FROM support_tickets
GROUP BY 1;

CREATE OR REPLACE TABLE ticket_volume_forecast AS
SELECT *
FROM AI_FORECAST(
  TABLE(ticket_volume_daily),
  horizon => '2026-12-31',
  time_col => 'ds',
  value_col => 'tickets',
  version => '2'
);

SELECT * FROM ticket_volume_forecast ORDER BY ds LIMIT 20;
