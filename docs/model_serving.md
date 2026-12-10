# Serving the churn model

**What it shows:** how a trained model becomes an endpoint that other systems can call. A trained model in a file is
not enough; a service has to answer requests.

## On Databricks

- File: `src/serve_churn_model.py`. Job task: `serve_churn_model`, which runs after training.
- Finds the newest version of `churn_classifier` in Unity Catalog.
- Creates the endpoint `churn-classifier` if it does not exist. The endpoint scales to zero when idle.
- Does not change an endpoint that already exists. Changing a live endpoint is a deliberate step.
- Sends one sample request and prints the prediction.

```python
answer = w.serving_endpoints.query(name=args.endpoint, dataframe_records=sample)
```

Creating an endpoint takes several minutes. Free Edition limits the number of endpoints, so check before you run it.

## Locally

There is no endpoint locally. The local pipeline loads the saved model from `local/models/churn_classifier.joblib` inside
`local/ml_churn.py`. To serve it locally, wrap that file in any web framework.

## Limits

- The endpoint is not part of the test suite. It needs a workspace.
- The smoke test checks that the endpoint answers, not that the prediction is right.

**Status:** Databricks only. Not run in this environment.
