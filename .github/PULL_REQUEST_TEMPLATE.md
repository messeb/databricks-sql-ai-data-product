## Description

<!-- What does this PR do? -->

## Type of Change

- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change (contract major version or removed output column)
- [ ] Documentation update
- [ ] Data contract change

## Testing

- [ ] `uv run --with pyyaml --with pytest --with pandas --with scikit-learn --with duckdb pytest tests -q` passes
- [ ] `cd local && uv run python run_all.py` runs
- [ ] `databricks bundle validate -t dev` passes (if Databricks files changed)

## Data Product Checklist

- [ ] Contract version bumped per SemVer (if output schema changed)
- [ ] `contracts/churn-data-product.odps.yaml` port versions match the contracts
- [ ] Contract status changes (for example draft to active) are called out and approved by a maintainer

## Checklist

- [ ] Self-review completed
- [ ] `CHANGELOG.md` updated under `[Unreleased]`
- [ ] Conventional commit messages used
