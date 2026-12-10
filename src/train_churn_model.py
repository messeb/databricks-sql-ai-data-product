"""Classic ML example: churn classifier with scikit-learn, tracked and registered with MLflow in Unity Catalog.

Writes customer_churn_predictions (in-sample scores, for demonstration).
"""

import sys
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from databricks.sdk import WorkspaceClient
from mlflow.models import infer_signature
from pyspark.sql import SparkSession
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SRC_DIR = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--src_dir=")), None)
HERE = Path(SRC_DIR) if SRC_DIR else Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import base_parser, ensure_schema  # noqa: E402

NUMERIC = ["tenure_months", "monthly_charges", "support_calls"]
CATEGORICAL = ["contract_type"]
TARGET = "churned"


def build_pipeline() -> Pipeline:
    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ]
    )
    return Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=1000))])


def main() -> None:
    parser = base_parser("Train and register a churn model")
    args = parser.parse_args()

    spark = SparkSession.builder.getOrCreate()
    ensure_schema(spark, args.catalog, args.schema)
    pdf = spark.table("customers").toPandas()

    X = pdf[NUMERIC + CATEGORICAL]
    y = pdf[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    mlflow.set_registry_uri("databricks-uc")
    # Jobs have no default MLflow experiment, so start_run() fails without one. Use a folder in the user's workspace.
    w = WorkspaceClient()
    folder = f"/Users/{w.current_user.me().user_name}/sql-llm-ml-examples"
    # MLflow does not create parent folders, so create the folder first.
    w.workspace.mkdirs(folder)
    mlflow.set_experiment(f"{folder}/churn")
    model_name = f"{args.catalog}.{args.schema}.churn_classifier"

    with mlflow.start_run(run_name="churn_logreg") as run:
        pipe = build_pipeline().fit(X_train, y_train)
        auc = roc_auc_score(y_test, pipe.predict_proba(X_test)[:, 1])
        mlflow.log_param("model", "logistic_regression")
        mlflow.log_metric("test_auc", auc)
        print(f"test AUC = {auc:.3f}")

        info = mlflow.sklearn.log_model(
            pipe,
            artifact_path="model",
            registered_model_name=model_name,
            signature=infer_signature(X_train, pipe.predict_proba(X_train)[:, 1]),
            input_example=X_train.head(3),
        )
        print(f"registered {model_name} from run {run.info.run_id}: {info.model_uri}")

    # Batch scoring with the logged model (same path you would use in a scheduled job).
    scored = X.copy()
    scored.insert(0, "customer_id", pdf["customer_id"])
    scored["churn_probability"] = pipe.predict_proba(X)[:, 1]
    scored["actual_churned"] = y
    spark.createDataFrame(scored).write.mode("overwrite").saveAsTable(
        f"{args.catalog}.{args.schema}.customer_churn_predictions"
    )
    print("wrote customer_churn_predictions")


if __name__ == "__main__":
    main()
