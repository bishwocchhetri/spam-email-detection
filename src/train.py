"""Train the spam detection model and save the artifact and metrics."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

from src.config import (
    METRICS_PATH,
    MODEL_PATH,
    RANDOM_STATE,
    TEST_SIZE,
    ensure_directories,
)
from src.data_loader import load_or_build_dataset
from src.features import build_pipeline


def train_model(
    data: pd.DataFrame | None = None,
    refresh_data: bool = False,
    use_remote: bool = True,
    model_path: Path = MODEL_PATH,
    metrics_path: Path = METRICS_PATH,
) -> dict:
    """Train the classifier, evaluate on a holdout set, and persist artifacts."""
    ensure_directories()

    if data is None:
        data = load_or_build_dataset(refresh=refresh_data, use_remote=use_remote)

    x_train, x_test, y_train, y_test = train_test_split(
        data["text"],
        data["target"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=data["target"],
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)

    y_pred = pipeline.predict(x_test)
    y_proba = pipeline.predict_proba(x_test)[:, 1]

    tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[0, 1]).ravel()
    report = classification_report(
        y_test,
        y_pred,
        target_names=["ham", "spam"],
        output_dict=True,
        zero_division=0,
    )

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
        "confusion_matrix": {
            "true_negatives": int(tn),
            "false_positives": int(fp),
            "false_negatives": int(fn),
            "true_positives": int(tp),
        },
        "classification_report": report,
        "dataset_size": int(len(data)),
        "train_samples": int(len(x_train)),
        "test_samples": int(len(x_test)),
        "spam_samples": int((data["target"] == 1).sum()),
        "ham_samples": int((data["target"] == 0).sum()),
        "test_size": TEST_SIZE,
        "random_state": RANDOM_STATE,
        "algorithm": "LogisticRegression + Word/Char TF-IDF",
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path, compress=3)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the spam detection model.")
    parser.add_argument(
        "--refresh-data",
        action="store_true",
        help="Rebuild dataset CSV and re-download UCI data instead of using cache.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip downloading external datasets and use local/seed data only.",
    )
    args = parser.parse_args()

    metrics = train_model(
        refresh_data=args.refresh_data,
        use_remote=not args.offline,
    )
    print("Model training complete.")
    print(f"Saved model:   {MODEL_PATH}")
    print(f"Saved metrics: {METRICS_PATH}")
    print(
        f"Samples: {metrics['dataset_size']} "
        f"({metrics['spam_samples']} spam / {metrics['ham_samples']} ham)"
    )
    print(
        f"Accuracy: {metrics['accuracy']:.4f} | Precision: {metrics['precision']:.4f} | "
        f"Recall: {metrics['recall']:.4f} | F1: {metrics['f1_score']:.4f} | "
        f"ROC-AUC: {metrics['roc_auc']:.4f}"
    )


if __name__ == "__main__":
    main()
