-- SQL AI functions on the support_tickets table.
-- Placeholders __CATALOG__, __SCHEMA__ and __LLM_ENDPOINT__ are filled in by src/run_sql.py.
-- Statements are separated by ';' and must not contain ';' inside string literals.

USE CATALOG __CATALOG__;
USE SCHEMA __SCHEMA__;

-- 1) Built-in task functions: no model choice, no prompt.
--    ai_analyze_sentiment -> 'positive' | 'negative' | 'neutral' | 'mixed'
--    ai_classify          -> one label from the given array
CREATE OR REPLACE TABLE support_tickets_ai AS
SELECT
  ticket_id,
  customer_id,
  text,
  ai_analyze_sentiment(text) AS sentiment,
  ai_classify(text, ARRAY('billing', 'technical', 'account', 'cancellation', 'praise', 'other')) AS category
FROM support_tickets;

-- 2) ai_extract -> structured fields pulled out of free text.
CREATE OR REPLACE TABLE support_tickets_extracted AS
SELECT
  ticket_id,
  ai_extract(text, ARRAY('product', 'urgency')) AS fields
FROM support_tickets;

-- 3) ai_query -> call any Foundation Model endpoint with your own prompt (general LLM access).
CREATE OR REPLACE TABLE support_tickets_summaries AS
SELECT
  ticket_id,
  ai_query(
    '__LLM_ENDPOINT__',
    CONCAT('Summarize this customer support ticket in one short sentence: ', text)
  ) AS summary
FROM support_tickets;

-- Quick look at the result.
SELECT t.ticket_id, a.category, a.sentiment, s.summary
FROM support_tickets_ai a
JOIN support_tickets t USING (ticket_id)
JOIN support_tickets_summaries s USING (ticket_id)
LIMIT 20;
