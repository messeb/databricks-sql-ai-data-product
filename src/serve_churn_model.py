"""Databricks task: deploy the latest churn model version to a Model Serving endpoint, then smoke-test it.

Creating an endpoint can take several minutes. The endpoint is created once and then reused.
Free Edition limits the number of endpoints; check the workspace before running this task.
"""

import sys
from pathlib import Path

import mlflow
from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import NotFound
from databricks.sdk.service.serving import EndpointCoreConfigInput, ServedEntityInput


SRC_DIR = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--src_dir=")), None)
HERE = Path(SRC_DIR) if SRC_DIR else Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import base_parser  # noqa: E402


def latest_version(model_name: str) -> str:
    mlflow.set_registry_uri("databricks-uc")
    versions = mlflow.MlflowClient().search_model_versions(f"name = '{model_name}'")
    return str(max(int(v.version) for v in versions))


def main() -> None:
    parser = base_parser("Serve the churn model")
    parser.add_argument("--endpoint", default="churn-classifier")
    args = parser.parse_args()
    model_name = f"{args.catalog}.{args.schema}.churn_classifier"
    version = latest_version(model_name)
    w = WorkspaceClient()

    try:
        w.serving_endpoints.get(args.endpoint)
        print(f"endpoint {args.endpoint} exists; not changing it (update it deliberately, see docs)")
    except NotFound:
        print(f"creating endpoint {args.endpoint} for {model_name} version {version}")
        w.serving_endpoints.create_and_wait(
            name=args.endpoint,
            config=EndpointCoreConfigInput(
                served_entities=[
                    ServedEntityInput(
                        entity_name=model_name,
                        entity_version=version,
                        workload_size="Small",
                        scale_to_zero_enabled=True,
                    )
                ]
            ),
        )

    # Smoke test with the same feature columns the model was trained on.
    sample = [{"tenure_months": 3, "monthly_charges": 95.0, "support_calls": 6, "contract_type": "month-to-month"}]
    answer = w.serving_endpoints.query(name=args.endpoint, dataframe_records=sample)
    print(f"smoke test predictions: {answer.predictions}")


if __name__ == "__main__":
    main()
