# ai_extract

Pulls named fields out of free text and returns them as a structure.

## On Databricks

```sql
SELECT ticket_id, ai_extract(text, ARRAY('product', 'urgency')) AS fields
FROM support_tickets;

-- Flatten the struct
SELECT ticket_id, fields.product, fields.urgency
FROM support_tickets_extracted;
```

- Signature (simplified): `ai_extract(content, fields ARRAY<STRING>)` → struct with one value per field name.
- Used in `sql/01_ai_functions.sql`, which writes `support_tickets_extracted.fields`.
- The field names are the schema. Name them as the business does (`product`, `amount`, `due_date`).

## Locally (DuckDB)

Not implemented. Local runs skip this function. To add it, ask the LLM for JSON and parse it in Python, as a UDF or a separate step.

## Status

- The function is used in the Databricks job, but this repo did not run that job, so the output shape is not checked here.
- The signature comes from memory of the Databricks docs and was not re-checked. Confirm it in the SQL reference before relying on it.

## Limits

- Missing fields come back as NULL. Check the null rate per field.
- Extracted values are model output. Put a check on them (see `contracts/`) before downstream use.

See also: [ai_classify](ai_classify.md), [ai_query](ai_query.md).
