# Churn model (scikit-learn)

**What it shows:** a classic machine-learning workflow: train a model on customer data, measure it on data it has not
seen, store it with its version, and score every customer. The model predicts the chance that a customer leaves.

On the sample data the model reaches a test AUC of about 0.93 (1.0 is perfect, 0.5 is guessing).

## What the model uses

- `tenure_months`, `monthly_charges`, `support_calls` (numbers, scaled)
- `contract_type` (one-hot encoded)
- Logistic regression, wrapped in one scikit-learn pipeline so preprocessing travels with the model.

## On Databricks

- File: `src/train_churn_model.py`. Job task: `train_churn_model`.
- Logs the run and its AUC with MLflow.
- Registers the model in Unity Catalog as `workspace.ai_examples.churn_classifier` (the registry URI is `databricks-uc`).
- Writes `customer_churn_predictions` with each customer's score.

## Locally (DuckDB)

- File: `local/ml_churn.py`. Same pipeline, same features.
- Saves the fitted pipeline to `local/models/churn_classifier.joblib`.
- Writes `customer_churn_predictions` to DuckDB.
- MLflow is not used locally.

## Limits

- The predictions in the table are in-sample. They show the pipeline, not a fair test. The AUC is measured on held-out data.
- A linear model is simple on purpose. Try other models only after you have a baseline and a way to measure it.

**Status:** runs locally, MLflow not run. Databricks task not run in this environment.
