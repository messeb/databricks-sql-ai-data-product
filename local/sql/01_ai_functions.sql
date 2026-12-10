-- Same shape as ../sql/01_ai_functions.sql (Databricks), run against local DuckDB.
-- Differences: ai_classify takes a comma-separated string instead of ARRAY(...),
-- ai_extract is not implemented locally, and ai_query takes only a prompt (no endpoint name).

CREATE OR REPLACE TABLE support_tickets_ai AS
SELECT
  ticket_id,
  customer_id,
  text,
  ai_analyze_sentiment(text) AS sentiment,
  ai_classify(text, 'billing,technical,account,cancellation,praise,other') AS category
FROM support_tickets;

CREATE OR REPLACE TABLE support_tickets_summaries AS
SELECT
  ticket_id,
  ai_query(CONCAT('Summarize this customer support ticket in one short sentence: ', text)) AS summary
FROM support_tickets;

SELECT t.ticket_id, a.category, a.sentiment, s.summary
FROM support_tickets_ai a
JOIN support_tickets t USING (ticket_id)
JOIN support_tickets_summaries s USING (ticket_id)
LIMIT 20;
