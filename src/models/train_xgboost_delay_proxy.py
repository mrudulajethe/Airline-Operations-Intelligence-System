import os
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier


DATA_PATH = "data/processed/model_training_dataset.csv"
MODEL_PATH = "models/xgboost_delay_risk_proxy_model.joblib"
METRICS_PATH = "reports/model_metrics.txt"


def main():
    os.makedirs("models", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    print("Loading model training dataset...")
    df = pd.read_csv(DATA_PATH)

    target = "high_delay_risk"

    feature_columns = [
        "year",
        "month",
        "quarter",
        "us_gateway_airport",
        "foreign_airport",
        "carrier",
        "operation_type",
        "total_departures",
        "scheduled_departures",
        "charter_departures",
        "avg_scheduled_share",
        "avg_charter_share",
        "avg_congestion_score",
        "avg_reliability_score",
        "is_peak_travel_month",
        "log_total_departures",
        "carrier_monthly_departures",
        "airport_monthly_departures",
        "route_monthly_departures",
    ]

    X = df[feature_columns]
    y = df[target]

    categorical_features = [
        "us_gateway_airport",
        "foreign_airport",
        "carrier",
        "operation_type",
    ]

    numeric_features = [
        col for col in feature_columns if col not in categorical_features
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_features,
            ),
            (
                "numeric",
                "passthrough",
                numeric_features,
            ),
        ]
    )

    model = XGBClassifier(
        n_estimators=250,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        eval_metric="logloss",
        random_state=42,
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    print("Training XGBoost delay-risk proxy model...")
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_proba)
    report = classification_report(y_test, y_pred)
    matrix = confusion_matrix(y_test, y_pred)

    print("\nModel Results")
    print("=" * 60)
    print(f"Accuracy: {accuracy:.4f}")
    print(f"ROC-AUC: {roc_auc:.4f}")
    print("\nClassification Report:")
    print(report)
    print("\nConfusion Matrix:")
    print(matrix)

    with open(METRICS_PATH, "w") as file:
        file.write("XGBoost Delay-Risk Proxy Model Metrics\n")
        file.write("=" * 60 + "\n")
        file.write(f"Accuracy: {accuracy:.4f}\n")
        file.write(f"ROC-AUC: {roc_auc:.4f}\n\n")
        file.write("Classification Report:\n")
        file.write(report)
        file.write("\nConfusion Matrix:\n")
        file.write(str(matrix))

    joblib.dump(pipeline, MODEL_PATH)

    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Metrics saved to: {METRICS_PATH}")


if __name__ == "__main__":
    main()