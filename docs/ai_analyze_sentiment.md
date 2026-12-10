# ai_analyze_sentiment

Returns the sentiment of a text as one of `positive`, `negative`, `neutral` or `mixed`.

## On Databricks

```sql
SELECT ticket_id, text, ai_analyze_sentiment(text) AS sentiment
FROM support_tickets;
```

- Task function: no prompt and no model choice.
- Used in `sql/01_ai_functions.sql`, which writes `support_tickets_ai.sentiment`.
- Each row is one model call. Store the result in a table instead of recomputing it.

## Locally (DuckDB)

Registered as a Python UDF in `local/ai_functions.py`.

- With `LLM_BASE_URL` set, it asks the model for one word.
- Without it, it uses keyword rules (`_NEG` and `_POS` lists). Results are labelled as offline output and will differ from the model.

## Example output

| ticket | sentiment |
|---|---|
| "I want to cancel … delete all my data" | negative |
| "Thanks for the quick help …" | positive |
| "Please add my colleague to our workspace" | neutral (keyword rules may say positive, because of "thanks") |

## Limits

- The model can misread sarcasm and mixed messages. `mixed` exists for that case.
- Check a sample against human labels before using the column for decisions.

See also: [ai_classify](ai_classify.md), [ai_query](ai_query.md).
