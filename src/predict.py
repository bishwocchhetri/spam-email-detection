"""Inference helpers for the spam detection model."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib

from src.config import MODEL_PATH, SPAM_THRESHOLD

_TOKEN_LABELS = {
    "urltoken": "contains link",
    "moneytoken": "money symbol",
    "emailtoken": "email address",
    "phonetoken": "phone number",
}


class SpamPredictor:
    """Lazy-loading wrapper around the trained scikit-learn pipeline."""

    def __init__(
        self,
        model_path: Path | str = MODEL_PATH,
        threshold: float = SPAM_THRESHOLD,
    ) -> None:
        self.model_path = Path(model_path)
        self.threshold = threshold
        self._model: Any | None = None

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def load(self) -> Any:
        """Load the model from disk, training it first if no artifact exists."""
        if self._model is None:
            if not self.model_path.exists():
                from src.train import train_model

                train_model(use_remote=False)
            self._model = joblib.load(self.model_path)
        return self._model

    def _top_signals(
        self, text: str, toward_spam: bool, limit: int = 5
    ) -> list[dict[str, Any]]:
        """Return the most influential human-readable features for a message."""
        model = self.load()
        features = model.named_steps["features"]
        clf = model.named_steps["clf"]

        vector = features.transform([text])
        coef = clf.coef_[0]
        names = features.get_feature_names_out()

        if vector.nnz == 0:
            return []

        indices = vector.nonzero()[1]
        contributions = vector[0, indices].toarray().ravel() * coef[indices]

        # Keep features pushing in the direction of the predicted class.
        direction = 1.0 if toward_spam else -1.0
        ranked = sorted(
            zip(indices, contributions, strict=True),
            key=lambda item: item[1] * direction,
            reverse=True,
        )

        def to_display(raw_name: str) -> str | None:
            token = raw_name.split("__", 1)[-1].strip()
            if token in _TOKEN_LABELS:
                return _TOKEN_LABELS[token]
            if "token" in token:
                return None
            # Show clean human-readable word tokens, not numeric/char fragments.
            if len(token) >= 3 and token.replace(" ", "").isalpha():
                return token
            return None

        signals: list[dict[str, Any]] = []
        seen: set[str] = set()

        # Prioritize readable word features, then fall back to char features.
        for allow_char in (False, True):
            for idx, score in ranked:
                if score * direction <= 0:
                    break
                raw_name = names[idx]
                if not allow_char and raw_name.startswith("char__"):
                    continue
                label = to_display(raw_name)
                if not label or label in seen:
                    continue
                seen.add(label)
                signals.append(
                    {
                        "feature": label,
                        "impact": round(float(abs(score)), 3),
                        "direction": "spam" if toward_spam else "ham",
                    }
                )
                if len(signals) >= limit:
                    return signals
        return signals

    def predict(self, text: str) -> dict[str, Any]:
        """Classify a single message and return probability and signals."""
        if text is None or not str(text).strip():
            raise ValueError("Text must not be empty.")

        model = self.load()
        proba = model.predict_proba([text])[0]
        classes = list(model.classes_)
        spam_index = classes.index(1) if 1 in classes else 0
        spam_probability = float(proba[spam_index])
        is_spam = spam_probability >= self.threshold

        return {
            "label": "spam" if is_spam else "ham",
            "is_spam": is_spam,
            "spam_probability": round(spam_probability, 4),
            "confidence": round(
                spam_probability if is_spam else 1.0 - spam_probability, 4
            ),
            "text_length": len(text),
            "signals": self._top_signals(text, toward_spam=is_spam),
        }

    def predict_batch(self, texts: list[str]) -> list[dict[str, Any]]:
        """Classify a batch of messages efficiently."""
        if not texts:
            return []
        cleaned = [str(t) for t in texts]
        if any(not t.strip() for t in cleaned):
            raise ValueError("All texts in a batch must be non-empty.")

        model = self.load()
        probabilities = model.predict_proba(cleaned)
        spam_index = list(model.classes_).index(1)
        results: list[dict[str, Any]] = []
        for text, proba in zip(cleaned, probabilities, strict=True):
            spam_probability = float(proba[spam_index])
            is_spam = spam_probability >= self.threshold
            results.append(
                {
                    "label": "spam" if is_spam else "ham",
                    "is_spam": is_spam,
                    "spam_probability": round(spam_probability, 4),
                    "confidence": round(
                        spam_probability if is_spam else 1.0 - spam_probability, 4
                    ),
                    "text_length": len(text),
                    "signals": self._top_signals(text, toward_spam=is_spam),
                }
            )
        return results


_default_predictor = SpamPredictor()


def get_predictor() -> SpamPredictor:
    """Return the shared application-wide predictor instance."""
    return _default_predictor


def predict(text: str) -> dict[str, Any]:
    """Predict the label of a single text using the shared predictor."""
    return get_predictor().predict(text)


def predict_batch(texts: list[str]) -> list[dict[str, Any]]:
    """Predict labels for multiple texts using the shared predictor."""
    return get_predictor().predict_batch(texts)
