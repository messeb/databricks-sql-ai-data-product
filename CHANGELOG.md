# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Community files, GitHub templates, dependabot and CI workflow.
- Examples for SQL UDFs (SQL and Python), pipe syntax, IDENTIFIER, SQL scripting, ai_forecast (optional preview), similar tickets (TF-IDF), contract quality checks, and a Model Serving endpoint for the churn model.
- Social preview image (`docs/assets/social-preview.png`).
- Data product descriptor and data contracts (`contracts/`) based on ODCS and ODPS, with contract tests.
- `docs/data-product.md` mapping the Building Data Products principles to this repository.

## [0.1.0] - 2026-12-10
### Added
- Databricks Asset Bundle with SQL AI functions, an LLM reply-drafting task and a churn model (scikit-learn, MLflow in Unity Catalog).
- Local DuckDB variant with the same three examples and offline fallbacks.
- Synthetic dataset and deterministic generator.
