import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# A fake response we'll use instead of calling the real Gemini API
FAKE_LLM_RESPONSE = """{
    "summary": "Test summary",
    "risk_level": "low",
    "key_changes": ["Change A"],
    "reviewer_checks": ["Check A"]
}"""


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_diff_returns_correct_shape():
    # patch temporarily replaces call_llm with a fake that returns FAKE_LLM_RESPONSE
    with patch("app.services.summarizer.call_llm", return_value=FAKE_LLM_RESPONSE):
        response = client.post(
            "/analyze-diff",
            json={"diff_text": Path("sample_data/sample_diff.patch").read_text()}
        )

    assert response.status_code == 200
    data = response.json()

    # Check all required fields are present
    assert "summary" in data
    assert "risk_level" in data
    assert "key_changes" in data
    assert "reviewer_checks" in data
    assert "files_changed" in data
    assert "added_lines" in data
    assert "removed_lines" in data
    assert "risk_keywords" in data


def test_analyze_diff_missing_body_returns_422():
    # Sending an empty body should be rejected by FastAPI schema validation
    response = client.post("/analyze-diff", json={})
    assert response.status_code == 422


def test_analyze_diff_llm_failure_returns_clear_error():
    # If the LLM call fails (e.g. no API key), the API should say why instead of a bare 500
    with patch("app.services.summarizer.call_llm", side_effect=RuntimeError("GEMINI_API_KEY is not set.")):
        response = client.post("/analyze-diff", json={"diff_text": "diff --git a/x b/x"})

    assert response.status_code == 500
    assert "GEMINI_API_KEY" in response.json()["detail"]
