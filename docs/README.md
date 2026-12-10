# Docs

One page per example. Each page explains what the example shows, how it works on Databricks, how it works locally, and its limits.

## AI in SQL

| Page | Question it answers |
|---|---|
| [Sentiment](ai_analyze_sentiment.md) | How does the customer feel? |
| [Classify](ai_classify.md) | What is the ticket about? |
| [Extract](ai_extract.md) | Which product, and how urgent? |
| [Query](ai_query.md) | What does the model say, given my prompt? |
| [Forecast](ai_forecast.md) | How many tickets next month? |

**Which function to use:**

- **Sentiment and classify** when the answer is one of a fixed set. They are consistent across runs.
- **Extract** when you need named fields from messy text.
- **Query** when none of the others fit: summaries, rewrites, drafts.
- **Forecast** for a time series, when you need a projection.

Each row is one model call, so filter or sample while you develop, and store results in a table.

## Functions and logic

| Page | Question it answers |
|---|---|
| [Reusable SQL functions](sql_udfs.md) | How do I write a rule once and reuse it? |
| [Readable queries](pipe_and_identifier.md) | How do I write a query that reads top to bottom? |
| [Scripting](sql_scripting.md) | How do I run several checks as one block? |

## Models and data quality

| Page | Question it answers |
|---|---|
| [LLM reply drafts](llm_reply_drafts.md) | Can a model draft the reply? |
| [Similar tickets](similar_tickets.md) | Which past tickets look like this one? |
| [Quality checks](contract_quality_checks.md) | Does the data still match its contract? |
| [Churn model](churn_model.md) | Which customers are likely to leave? |
| [Model serving](model_serving.md) | How does the model answer requests? |

## Product

| Page | Question it answers |
|---|---|
| [Data product](data-product.md) | How does this repo follow the Building Data Products principles? |
