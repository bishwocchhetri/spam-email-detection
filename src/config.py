"""Project-wide paths and configuration constants."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

MODELS_DIR = BASE_DIR / "models"
MODEL_PATH = MODELS_DIR / "spam_model.joblib"
METRICS_PATH = MODELS_DIR / "metrics.json"

DATASET_PATH = PROCESSED_DATA_DIR / "spam_dataset.csv"
UCI_SMS_ZIP_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"
)

RANDOM_STATE = 42
TEST_SIZE = 0.2
SPAM_THRESHOLD = 0.5

APP_NAME = "Spam Email Detector"
APP_VERSION = "1.0.0"


def ensure_directories() -> None:
    """Create data and model directories if they do not exist."""
    for directory in (RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
