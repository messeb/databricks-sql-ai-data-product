<p align="center">
  <img src="docs/assets/social-preview.png" alt="SQL AI, LLM and ML examples: a data product on Databricks and DuckDB" width="100%">
</p>

# SQL AI, LLM and ML examples

[![CI](https://github.com/messeb/databricks-sql-ai-data-product/actions/workflows/ci.yml/badge.svg)](https://github.com/messeb/databricks-sql-ai-data-product/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A customer-support data product. It answers three questions about the support team's work: how do customers feel, what
are they asking about, and which customers are likely to leave. Each answer is built from the same tables, checked
against data contracts, and runs on Databricks or on your own machine.

## What the examples show

- **Understand tickets with SQL.** Sentiment, category, extracted fields and summaries, written as normal SQL. [Docs](docs/README.md#ai-in-sql)
- **Reuse logic.** A risk rule written once as a function and called from any query. [Docs](docs/sql_udfs.md)
- **Write readable queries.** Pipe syntax reads top to bottom, and table names can come from config. [Docs](docs/pipe_and_identifier.md)
- **Run checks as one block.** A scripted check that saves data only when it passes. [Docs](docs/sql_scripting.md)
- **Draft replies.** A language model writes a first reply for the most negative tickets. [Docs](docs/llm_reply_drafts.md)
- **Find related tickets.** The three closest past tickets for each ticket, with a similarity score. [Docs](docs/similar_tickets.md)
- **Keep data honest.** Quality rules from the data contracts stop the pipeline when data breaks them. [Docs](docs/contract_quality_checks.md)
- **Predict churn.** A model trained, tracked and scored for every customer. [Docs](docs/churn_model.md)
- **Serve the model.** An endpoint other systems can call for a prediction. [Docs](docs/model_serving.md)
- **Forecast volume.** A projection of ticket volume into the next weeks. [Docs](docs/ai_forecast.md)

Every page in [docs/](docs/README.md) explains the example, how it works on Databricks and on your machine, and its limits.

## The data

Synthetic data, generated with a fixed seed: 400 customers and 300 support tickets. Nothing here is real customer data.
Regenerate it with `python3 data/make_data.py`.

## Deployment

### Choose a language model

The model is optional. Without one, the examples still run and use labelled fallback output.

| Option | Set | Best for |
|---|---|---|
| Fallback | nothing | Trying it out, CI |
| Ollama | `LLM_BASE_URL`, `LLM_MODEL` | Running a model on your machine |
| OpenAI-compatible | `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` | A hosted model |
| Databricks endpoint | `BUNDLE_VAR_llm_endpoint` | The Databricks job |

### Run on your machine

```bash
cd local
cp .env.example .env         # optional: set your LLM, or leave it empty for the fallback
uv run python run_all.py     # runs every example and writes ai_examples.duckdb
duckdb ai_examples.duckdb    # look at the results
```

With Ollama:

```bash
ollama pull llama3.2
cd local && uv run python run_all.py
```

### Run on Databricks

Works on Free Edition and on Pro. You need a Databricks CLI profile.

```bash
cp .env.example .env                  # set DATABRICKS_CONFIG_PROFILE and BUNDLE_VAR_llm_endpoint
set -a; source .env; set +a           # load the variables into this shell

databricks auth login --host https://<your-workspace>.cloud.databricks.com --profile "$DATABRICKS_CONFIG_PROFILE"   # first time only
databricks bundle validate -t dev
databricks bundle deploy   -t dev
databricks bundle run      -t dev sql_llm_ml_examples
```

Before the first run, check that the endpoint name exists under *Serving > Foundation Models*. A wrong name makes the AI
tasks fail. `ai_forecast_optional` logs a warning and continues if its preview is off. `serve_churn_model` always runs,
and creating its endpoint takes several minutes and counts against your endpoint limit.

### Environment variables

| Variable | Where | What it sets |
|---|---|---|
| `LLM_BASE_URL` | Your machine | Chat endpoint. Empty uses the fallback. |
| `LLM_MODEL` | Your machine | Model name. Default `llama3.2`. |
| `LLM_API_KEY` | Your machine | Key, only if the endpoint needs one. |
| `DATABRICKS_CONFIG_PROFILE` | Databricks CLI | Which CLI profile to use. |
| `BUNDLE_VAR_llm_endpoint` | Databricks | Endpoint for the AI functions and the LLM task. |
| `BUNDLE_VAR_catalog` | Databricks | Unity Catalog catalog. Default `workspace`. |
| `BUNDLE_VAR_schema` | Databricks | Schema for tables and the model. Default `ai_examples`. |

Templates: [`local/.env.example`](local/.env.example) and [`.env.example`](.env.example). Copy them to `.env`; both are git-ignored.

### Run the tests

```bash
uv run --with pyyaml --with pytest --with pandas --with scikit-learn --with duckdb pytest tests -q
```

## Status

- **Run and checked:** the local pipeline, the data contract checks, and the tests.
- **Validated but not run:** the Databricks bundle passes `bundle validate`. The job itself has not been run on a workspace yet.
- **Not included:** Python table functions (UDTF) and Vector Search. Free Edition may not include Vector Search.

## Project layout

```
databricks.yml        bundle definition
resources/            the job: 11 tasks on serverless compute
src/                  Databricks tasks, plus shared pure-Python code
sql/                  Databricks SQL examples
local/                the same examples on DuckDB
contracts/            data contracts and product descriptor
data/                 synthetic data and its generator
docs/                 one page per example
tests/                contract and example tests
```

## Data product

The outputs follow the *Building Data Products* principles: each output has a data contract with a schema, keys, quality
rules and a lifecycle status, and a product descriptor links them together. See [docs/data-product.md](docs/data-product.md).

## Contributing and license

- [CONTRIBUTING.md](CONTRIBUTING.md): setup, pull requests, and how contract versions change
- [SECURITY.md](SECURITY.md): report vulnerabilities privately
- [SUPPORT.md](SUPPORT.md): where to get help
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CHANGELOG.md](CHANGELOG.md)
- MIT License. See [LICENSE](LICENSE).
