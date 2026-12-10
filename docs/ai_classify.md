# ai_classify

Picks exactly one label from a list you provide.

## On Databricks

```sql
SELECT ticket_id,
  ai_classify(text, ARRAY('billing', 'technical', 'account', 'cancellation', 'praise', 'other')) AS category
FROM support_tickets;
```

- Signature (simplified): `ai_classify(content, labels ARRAY<STRING>)` → one label from the array.
- Used in `sql/01_ai_functions.sql`, which writes `support_tickets_ai.category`.
- Keep the label list short and mutually exclusive. Use `other` as a fallback label.

## Locally (DuckDB)

```sql
ai_classify(text, 'billing,technical,account,cancellation,praise,other')
```

- Takes a comma-separated string instead of an array.
- With `LLM_BASE_URL` set, the model picks the label. Otherwise keyword rules pick it, and anything unmatched becomes `other`.

## Tips

- Write the labels as the business sees them. The model follows the names.
- Compare output with `true_category` in `data/support_tickets.csv` to measure accuracy. That column is for evaluation only.

See also: [ai_analyze_sentiment](ai_analyze_sentiment.md), [ai_extract](ai_extract.md).
