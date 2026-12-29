"""Integration tests for the FastAPI spam detection endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_home_page_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Spam Email Detector" in response.text


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["model_loaded"] is True


def test_predict_spam_lottery_email(client):
    payload = {
        "subject": "CONGRATULATIONS WINNER! Claim $1,500,000 prize now",
        "text": (
            "Dear lucky winner, you won our international lottery jackpot. "
            "Send your bank details to claim free money urgently at "
            "http://claim-prize-now.example.com today!"
        ),
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "spam"
    assert data["is_spam"] is True
    assert 0.5 < data["spam_probability"] <= 1.0
    assert 0.5 <= data["confidence"] <= 1.0


def test_predict_spam_phishing_without_subject(client):
    payload = {
        "text": (
            "Urgent security alert! Verify your account password immediately at "
            "https://account-verify-login.example.info or your bank account will be suspended."
        )
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    assert response.json()["is_spam"] is True


def test_predict_legitimate_work_email(client):
    payload = {
        "subject": "Weekly project status update",
        "text": (
            "Hi team, here are the notes from today's engineering sync. "
            "We finished reviewing the pull requests and updated the documentation. "
            "Our next meeting is scheduled for Friday at 10 AM. Best regards, Sarah."
        ),
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["label"] == "ham"
    assert data["is_spam"] is False
    assert data["spam_probability"] < 0.5


def test_predict_empty_text_returns_422(client):
    assert client.post("/predict", json={"text": ""}).status_code == 422
    assert client.post("/predict", json={"text": "    \n  "}).status_code == 422


def test_predict_missing_text_returns_422(client):
    response = client.post("/predict", json={"subject": "No body provided"})
    assert response.status_code == 422


def test_batch_predict(client):
    payload = {
        "texts": [
            "FREE VIAGRA and miracle weight loss pills! Buy now at www.cheap-pills.example.biz",
            "Hi Priya, attached are the slides for tomorrow's quarterly budget review meeting.",
        ]
    }
    response = client.post("/predict/batch", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert len(data["results"]) == 2
    assert data["results"][0]["is_spam"] is True
    assert data["results"][1]["is_spam"] is False


def test_batch_predict_rejects_empty_list(client):
    response = client.post("/predict/batch", json={"texts": []})
    assert response.status_code == 422


def test_model_info(client):
    response = client.get("/model/info")
    assert response.status_code == 200
    data = response.json()
    assert data["model_loaded"] is True
    assert "metrics" in data
    assert data["metrics"]["accuracy"] > 0.8
