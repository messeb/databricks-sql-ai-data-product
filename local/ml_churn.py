"""Classic ML example: churn classifier with scikit-learn, stored locally (local equivalent of train_churn_model.py).

Writes customer_churn_predictions to DuckDB and the fitted pipeline to models/churn_classifier.joblib.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["tenure_months", "monthly_charges", "support_calls"]
CATEGORICAL = ["contract_type"]
TARGET = "churned"
MODEL_DIR = Path(__file__).resolve().parent / "models"


def build_pipeline() -> Pipeline:
    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ]
    )
    return Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=1000))])


def run(con: duckdb.DuckDBPyConnection) -> None:
    pdf = con.sql("SELECT * FROM customers").df()
    X = pdf[NUMERIC + CATEGORICAL]
    y = pdf[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    pipe = build_pipeline().fit(X_train, y_train)
    auc = roc_auc_score(y_test, pipe.predict_proba(X_test)[:, 1])
    print(f"test AUC = {auc:.3f}")

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(pipe, MODEL_DIR / "churn_classifier.joblib")

    scored = pdf[["customer_id"]].copy()
    scored["churn_probability"] = pipe.predict_proba(X)[:, 1]
    scored["actual_churned"] = y
    con.register("scored_df", scored)
    con.execute("CREATE OR REPLACE TABLE customer_churn_predictions AS SELECT * FROM scored_df")
    print(f"wrote customer_churn_predictions ({len(scored)} rows); model saved to {MODEL_DIR}")
