# ai_query

General-purpose call to a model endpoint with your own prompt. Use it when none of the task functions fit.

## On Databricks

```sql
SELECT ticket_id,
  ai_query(
    'databricks-meta-llama-3-3-70b-instruct',
    CONCAT('Summarize this customer support ticket in one short sentence: ', text)
  ) AS summary
FROM support_tickets;
```

- Signature (simplified): `ai_query(endpoint_name, prompt)` → text.
- The endpoint must exist in your workspace. Free Edition exposes only some models. Check *Serving > Foundation Models*.
- Set the endpoint once in the bundle: `databricks bundle deploy -t dev --var llm_endpoint=<name>`, or export `BUNDLE_VAR_llm_endpoint=<name>`. The job passes it to `sql/01_ai_functions.sql` as `__LLM_ENDPOINT__`.
- The job also calls the same endpoint through the SDK in `src/llm_reply_drafts.py`.

## Locally (DuckDB)

```sql
ai_query(CONCAT('Summarize this customer support ticket in one short sentence: ', text))
```

- One argument: the prompt. The endpoint comes from the environment (`LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`).
- Without `LLM_BASE_URL`, returns a labelled offline fallback, not a summary.

## Model choice

| Setup | Endpoint / `LLM_BASE_URL` | Notes |
|---|---|---|
| Databricks Foundation Model | endpoint name, e.g. `databricks-meta-llama-3-3-70b-instruct` | Check availability on your workspace tier (Free Edition exposes fewer models). |
| Ollama (local) | `http://localhost:11434/v1`, `LLM_MODEL=llama3.2` | No key needed. Runs on your machine. |
| OpenAI-compatible cloud | `https://api.openai.com/v1`, `LLM_API_KEY` set | Data leaves your environment. Check your data policy first. |

## Tips

- Put the instruction in the prompt and the data after it. Limit the output length in the prompt.
- Store results in a table. Model output can change between runs.
- Test with a `LIMIT` first. Each row is one call.

See also: [ai_analyze_sentiment](ai_analyze_sentiment.md), [ai_classify](ai_classify.md), [Deployment](../README.md#deployment).
