"""Feature extraction and model pipeline construction."""

from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from src.config import RANDOM_STATE
from src.preprocessing import clean_text


def build_feature_union() -> FeatureUnion:
    """Combine word-level and character-level TF-IDF features.

    ``clean_text`` is passed as the vectorizer ``preprocessor`` so raw text can
    be fed directly to ``fit`` and ``predict`` without train/serve skew.
    """
    word_tfidf = TfidfVectorizer(
        preprocessor=clean_text,
        lowercase=False,
        token_pattern=r"(?u)\b\w\w+\b",
        ngram_range=(1, 2),
        max_features=15000,
        sublinear_tf=True,
        min_df=1,
        strip_accents="unicode",
    )
    char_tfidf = TfidfVectorizer(
        preprocessor=clean_text,
        lowercase=False,
        analyzer="char_wb",
        ngram_range=(3, 5),
        max_features=30000,
        sublinear_tf=True,
        min_df=2,
        strip_accents="unicode",
    )
    return FeatureUnion(
        transformer_list=[("word", word_tfidf), ("char", char_tfidf)],
        n_jobs=None,
    )


def build_pipeline() -> Pipeline:
    """Build the end-to-end spam classification pipeline."""
    return Pipeline(
        steps=[
            ("features", build_feature_union()),
            (
                "clf",
                LogisticRegression(
                    alpha=0.2,
                    max_iter=1000,
                    solver="auto",
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )
