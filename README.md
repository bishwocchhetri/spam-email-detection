# Spam Email Detector

[![CI](https://github.com/bishwocchhetri/spam-email-detection/actions/workflows/ci.yml/badge.svg)](https://github.com/bishwocchhetri/spam-email-detection/actions/workflows/ci.yml)

A production-ready machine learning web application and REST API that classifies emails and SMS messages as **spam** or **ham (legitimate)** using **scikit-learn**, **FastAPI**, and **Logistic Regression** over combined word-level and character-level TF-IDF features.

## Live Demo

- **Web App:** https://spam-email-detector-bishwo-lnem.onrender.com
- **Interactive API Docs (Swagger UI):** https://spam-email-detector-bishwo-lnem.onrender.com/docs

> Note: Hosted on Render's free tier, so the first request after ~15 minutes of inactivity may take 30–50 seconds while the service spins up.

## Model Performance

Trained and evaluated on a stratified 80/20 split of **5,283 messages** (UCI SMS Spam Collection + curated email examples covering phishing, lottery scams, crypto schemes, fake invoices, and realistic workplace/personal emails).

| Metric | Score |
| --- | --- |
| **Accuracy** | **98.77%** |
| **Precision (spam)** | **96.35%** |
| **Recall (spam)** | **94.29%** |
| **F1-score (spam)** | **95.31%** |
| **ROC-AUC** | **0.9926** |

## Features

- **Clean text preprocessing** — strips HTML tags, unescapes HTML entities, and normalizes URLs, email addresses, phone numbers, and currency symbols into informative tokens (`urltoken`, `emailtoken`, etc.).
- **Hybrid TF-IDF features** — word unigrams/bigrams plus character n-grams (3–5) to catch obfuscated spam keywords and typos.
- **Explainable predictions** — returns `spam_probability`, `confidence`, and the top keywords/signals influencing each result.
- **Interactive web UI** — clean responsive page at `/` with one-click example messages and live results.
- **REST API** — single prediction (`POST /predict`), batch prediction up to 100 items (`POST /predict/batch`), health check (`/health`), and model metrics (`/model/info`).
- **Reproducible training** — processed dataset CSV is committed to the repo, so training works offline and on Render in seconds.
- **Tested & deployable** — 18 pytest tests, GitHub Actions CI, Render Blueprint (`render.yaml`), and Dockerfile included.

## Project Structure

```text
SPAM EMAIL DETECTION/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI routes, Pydantic schemas, CORS, lifespan
│   └── ui.py                # Embedded single-page web interface
├── data/
│   ├── processed/
│   │   └── spam_dataset.csv # Combined labeled dataset used for training
│   └── raw/                 # Downloaded UCI archive cache (gitignored)
├── models/
│   ├── metrics.json         # Holdout evaluation metrics (tracked)
│   └── spam_model.joblib    # Trained pipeline artifact (gitignored, rebuilt)
├── notebooks/
│   └── 01_eda.ipynb         # EDA and model training walkthrough notebook
├── src/
│   ├── __init__.py
│   ├── config.py            # Paths, constants, hyperparameters
│   ├── data_loader.py       # Dataset download, merging, cleaning, caching
│   ├── evaluate.py          # Holdout evaluation & confusion matrix
│   ├── features.py          # TF-IDF FeatureUnion + LogisticRegression pipeline
│   ├── predict.py           # SpamPredictor with explainable top signals
│   ├── preprocessing.py     # Text normalization helpers
│   ├── seed_data.py         # Curated spam/ham email examples
│   └── train.py             # Training CLI & artifact persistence
├── tests/
│   ├── __init__.py
│   ├── test_api.py          # FastAPI endpoint integration tests
│   └── test_preprocessing.py# Preprocessing unit tests
├── .github/workflows/ci.yml # GitHub Actions CI workflow
├── Dockerfile               # Container build definition
├── render.yaml              # Render Blueprint specification
├── requirements.txt         # Pinned Python dependencies
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/bishwocchhetri/spam-email-detection.git
cd spam-email-detection
```

### 2. Create a virtual environment & install dependencies

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

> Requires **Python 3.13** (tested on 3.13.9).

### 3. Train the model (optional — API auto-trains if model file is missing)

```bash
python -m src.train
```

Use `--refresh-data` to rebuild `data/processed/spam_dataset.csv` and re-download the UCI SMS dataset, or `--offline` to train strictly from local data without network access.

### 4. Run the web app & API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open **http://localhost:8000** in your browser, or visit **http://localhost:8000/docs** for Swagger documentation.

### 5. Run evaluation & tests

```bash
python -m src.evaluate
pytest -v
```

## API Reference

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Web UI (HTML page) |
| `GET` | `/health` | Health check & model readiness |
| `POST` | `/predict` | Classify one message |
| `POST` | `/predict/batch` | Classify 1–100 messages |
| `GET` | `/model/info` | Model version, threshold & holdout metrics |
| `GET` | `/docs` | Swagger UI |

### Example request

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"subject": "Winner prize alert", "text": "Congratulations! Claim your free $1,000,000 prize now at https://claim-prize.example.com"}'
```

Example response:

```json
{
  "label": "spam",
  "is_spam": true,
  "spam_probability": 0.9991,
  "confidence": 0.9991,
  "text_length": 109,
  "signals": [
    { "feature": "contains link", "impact": 0.52, "direction": "spam" },
    { "feature": "free", "impact": 0.38, "direction": "spam" }
  ]
}
```

## Docker

```bash
docker build -t spam-email-detector .
docker run -p 8000:8000 spam-email-detector
```

## Deployment on Render

Deployment is configured declaratively via [`render.yaml`](render.yaml) (Render Blueprint):

- **Runtime:** Python 3.13.9
- **Build command:** `pip install --upgrade pip && pip install -r requirements.txt && python -m src.train`
- **Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Health check:** `/health`
- **Auto-deploy:** Pushes to `main` automatically trigger redeployment.

To deploy your own copy from the Render Dashboard: **New → Blueprint Instance → select this GitHub repository → Apply**.

## Dataset Sources

- **UCI SMS Spam Collection** (5,574 real SMS messages; Almeida & Hidalgo, 2011).
- **Curated email examples** (`src/seed_data.py`) to cover longer email-style content such as subject lines, formal greetings, phishing URLs, and workplace correspondence.

## License

MIT
