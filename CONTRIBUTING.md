# Contributing

Thank you for your interest in contributing!

## Development Setup

1. Fork and clone the repository.
2. Local variant (no cloud account needed):
   ```bash
   cd local && uv run python run_all.py
   ```
3. Contract tests:
   ```bash
   uv run --with pyyaml --with pytest --with pandas --with scikit-learn --with duckdb pytest tests -q
   ```
4. Databricks bundle (needs a Databricks CLI profile):
   ```bash
   databricks bundle validate -t dev -p <profile>
   ```
5. Create a feature branch: `git checkout -b feat/my-feature`

## How to Contribute

### Reporting Bugs
- Search existing issues first.
- Include reproduction steps, expected vs actual behavior, and environment (OS, Python, DuckDB or Databricks runtime).

### Suggesting Features
- Open a GitHub Discussion (Ideas) or an issue with the `enhancement` label.
- Explain the use case, not just the feature.

### Submitting Pull Requests
1. Make sure the CI checks pass.
2. Update `CHANGELOG.md` under `[Unreleased]`.
3. If you change a data output, update its data contract version (see below).
4. Open a PR against `main` with a descriptive title.

## Data Product Changes

Data contracts in `contracts/` are the source of truth for the shape of each output. Follow SemVer:

- **Patch**: documentation or quality-rule fixes that do not change the schema.
- **Minor**: new optional columns.
- **Major**: removed or renamed columns, changed meaning, or changed types. Major changes need an issue first and a deprecation period.

Changes to a contract status (for example `draft` to `active`) are human decisions and are reviewed in a PR.

## Commit Message Convention

Use [Conventional Commits](https://www.conventionalcommits.org): `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`.

## Code Style

Python: standard library style, type hints where they help, no unused imports. SQL: uppercase keywords, one clause per line.
