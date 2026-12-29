"""FastAPI application exposing the spam detection model and web UI."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from typing import Annotated, Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, StringConstraints

from app.ui import INDEX_HTML
from src.config import APP_NAME, APP_VERSION, METRICS_PATH
from src.predict import get_predictor

NonEmptyText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50000)
]


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Warm up the ML model at startup so requests are served immediately."""
    get_predictor().load()
    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "Machine learning API to classify emails and SMS messages as spam or ham "
        "(legitimate). Built with scikit-learn TF-IDF and Logistic Regression."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SignalItem(BaseModel):
    feature: str = Field(..., description="Keyword or token influencing prediction")
    impact: float = Field(..., description="Relative contribution strength")
    direction: Literal["spam", "ham"]


class PredictRequest(BaseModel):
    text: NonEmptyText = Field(..., description="Email or SMS body text to classify")
    subject: str | None = Field(
        default=None,
        max_length=500,
        description="Optional email subject line (prepended to body)",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "subject": "Urgent account verification",
                    "text": (
                        "Dear customer, verify your password immediately at "
                        "http://fake-bank.example.com or your account is closed."
                    ),
                }
            ]
        }
    }


class PredictResponse(BaseModel):
    label: Literal["spam", "ham"]
    is_spam: bool
    spam_probability: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    text_length: int
    signals: list[SignalItem]


class BatchPredictRequest(BaseModel):
    texts: list[NonEmptyText] = Field(..., min_length=1, max_length=100)


class BatchPredictResponse(BaseModel):
    count: int
    results: list[PredictResponse]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_loaded: bool
    version: str


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home() -> HTMLResponse:
    """Serve the interactive single-page web interface."""
    return HTMLResponse(content=INDEX_HTML)


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health() -> HealthResponse:
    """Health check endpoint used by Render and load balancers."""
    predictor = get_predictor()
    try:
        predictor.load()
        loaded = predictor.is_loaded
    except Exception:  # noqa: BLE001
        loaded = False
    if not loaded:
        raise HTTPException(status_code=503, detail="Model is not available.")
    return HealthResponse(status="ok", model_loaded=True, version=APP_VERSION)


@app.post("/predict", response_model=PredictResponse, tags=["Prediction"])
async def predict_message(payload: PredictRequest) -> PredictResponse:
    """Classify a single email or SMS message."""
    combined = f"{payload.subject}\n\n{payload.text}" if payload.subject else payload.text
    try:
        result = get_predictor().predict(combined)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=500, detail="Model inference failed unexpectedly."
        ) from exc
    return PredictResponse(**result)


@app.post("/predict/batch", response_model=BatchPredictResponse, tags=["Prediction"])
async def predict_batch(payload: BatchPredictRequest) -> BatchPredictResponse:
    """Classify up to 100 messages in a single request."""
    try:
        results = get_predictor().predict_batch(payload.texts)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return BatchPredictResponse(
        count=len(results),
        results=[PredictResponse(**r) for r in results],
    )


@app.get("/model/info", tags=["System"])
async def model_info() -> dict[str, Any]:
    """Return model metadata and holdout evaluation metrics."""
    predictor = get_predictor()
    predictor.load()
    metrics: dict[str, Any] = {}
    if METRICS_PATH.exists():
        try:
            metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            metrics = {}
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "model_loaded": predictor.is_loaded,
        "threshold": predictor.threshold,
        "metrics": metrics,
    }
