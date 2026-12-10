# Local DuckDB variant

Same three examples as the Databricks bundle, running on a local DuckDB file. See the top-level README for the mapping.

```bash
uv run python run_all.py
```

- `ai_functions.py` registers `ai_analyze_sentiment`, `ai_classify` and `ai_query` as DuckDB Python UDFs.
  Without `LLM_BASE_URL` they use keyword rules, so the output is deterministic and labelled `[offline fallback]`.
- Set `LLM_BASE_URL` (+ `LLM_MODEL`, optional `LLM_API_KEY`) to use any OpenAI-compatible chat endpoint.
- Output database: `ai_examples.duckdb`. Model: `models/churn_classifier.joblib`.
- Differences from Databricks: `ai_classify` takes a comma-separated string instead of `ARRAY(...)`; there is no
  `ai_extract`; `ai_query` takes just a prompt, not an endpoint name.
