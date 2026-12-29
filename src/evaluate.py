"""Evaluate a trained spam model on the held-out test set."""

from __future__ import annotations

from pathlib import Path

import joblib
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from src.config import MODEL_PATH, RANDOM_STATE, TEST_SIZE
from src.data_loader import load_or_build_dataset


def evaluate_saved_model(model_path: Path = MODEL_PATH) -> dict:
    """Load the saved pipeline and print evaluation metrics on the holdout split."""
    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found at {model_path}. Run 'python -m src.train' first."
        )

    data = load_or_build_dataset(refresh=False, use_remote=False)
    _, x_test, _, y_test = train_test_split(
        data["text"],
        data["target"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=data["target"],
    )

    model = joblib.load(model_path)
    y_pred = model.predict(x_test)

    report_text = classification_report(
        y_test, y_pred, target_names=["ham", "spam"], zero_division=0
    )
    matrix = confusion_matrix(y_test, y_pred, labels=[0, 1]).tolist()

    print("Classification report (holdout set):")
    print(report_text)
    print(f"Confusion matrix [[TN, FP], [FN, TP]]: {matrix}")

    return {"report": report_text, "confusion_matrix": matrix}


if __name__ == "__main__":
    evaluate_saved_model()
