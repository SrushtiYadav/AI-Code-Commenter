"""
Tests for the Flask API endpoints.
Runs without a live Ollama instance by patching the service layer.
"""
import json
import pytest
from unittest.mock import patch

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.app import app


@pytest.fixture
def client():
    """Create a Flask test client."""
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# ---------------------------------------------------------------------------
# GET /
# ---------------------------------------------------------------------------

def test_index_serves_html(client):
    """GET / should return 200 and HTML content."""
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"<!DOCTYPE html>" in resp.data or b"html" in resp.data.lower()


# ---------------------------------------------------------------------------
# GET /api/health
# ---------------------------------------------------------------------------

def test_health_returns_json(client):
    """GET /api/health should always return JSON with expected keys."""
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert "status" in data
    assert "ollama" in data
    assert "model" in data
    assert "model_installed" in data


def test_health_offline_when_ollama_down(client):
    """Health endpoint reports offline status when Ollama is unreachable."""
    offline = {
        "online": False,
        "model_installed": False,
        "target_model": "qwen2.5-coder:3b",
        "available_models": [],
        "message": "Ollama is offline.",
    }
    with patch("backend.app.check_ollama_health", return_value=offline):
        resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ollama"] is False
    assert data["status"] == "offline"


def test_health_online_model_ready(client):
    """Health endpoint reports ok when Ollama is online and model is installed."""
    online = {
        "online": True,
        "model_installed": True,
        "target_model": "qwen2.5-coder:3b",
        "available_models": ["qwen2.5-coder:3b"],
        "message": "Ollama is running and ready.",
    }
    with patch("backend.app.check_ollama_health", return_value=online):
        resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ollama"] is True
    assert data["model_installed"] is True
    assert data["status"] == "ok"


# ---------------------------------------------------------------------------
# POST /api/generate - validation errors
# ---------------------------------------------------------------------------

def test_generate_requires_json(client):
    """POST /api/generate without JSON content-type returns 400."""
    resp = client.post("/api/generate", data="not json")
    assert resp.status_code == 400


def test_generate_empty_code_returns_400(client):
    """POST /api/generate with empty code returns 400."""
    resp = client.post(
        "/api/generate",
        data=json.dumps({"code": "", "language": "python", "style": "standard", "detail": "standard"}),
        content_type="application/json",
    )
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_generate_whitespace_code_returns_400(client):
    """POST /api/generate with whitespace-only code returns 400."""
    resp = client.post(
        "/api/generate",
        data=json.dumps({"code": "   \n\t  ", "language": "python", "style": "standard", "detail": "standard"}),
        content_type="application/json",
    )
    assert resp.status_code == 400


def test_generate_unsupported_language_returns_400(client):
    """POST /api/generate with unsupported language returns 400."""
    resp = client.post(
        "/api/generate",
        data=json.dumps({"code": "x=1", "language": "brainfuck", "style": "standard", "detail": "standard"}),
        content_type="application/json",
    )
    assert resp.status_code == 400
    assert "language" in resp.get_json()["error"].lower() or "unsupported" in resp.get_json()["error"].lower()


def test_generate_invalid_style_returns_400(client):
    """POST /api/generate with an invalid style for the language returns 400."""
    resp = client.post(
        "/api/generate",
        data=json.dumps({"code": "x=1", "language": "python", "style": "jsdoc", "detail": "standard"}),
        content_type="application/json",
    )
    assert resp.status_code == 400


def test_generate_invalid_detail_returns_400(client):
    """POST /api/generate with an invalid detail level returns 400."""
    resp = client.post(
        "/api/generate",
        data=json.dumps({"code": "x=1", "language": "python", "style": "standard", "detail": "extreme"}),
        content_type="application/json",
    )
    assert resp.status_code == 400


def test_generate_code_too_large_returns_400(client):
    """POST /api/generate with code exceeding 64 KB returns 400."""
    big_code = "x = 1\n" * 15000  # well over 64 KB
    resp = client.post(
        "/api/generate",
        data=json.dumps({"code": big_code, "language": "python", "style": "standard", "detail": "standard"}),
        content_type="application/json",
    )
    assert resp.status_code == 400
    assert "64" in resp.get_json()["error"] or "KB" in resp.get_json()["error"]


# ---------------------------------------------------------------------------
# POST /api/generate - successful generation (mocked)
# ---------------------------------------------------------------------------

def _mock_success(code, language, style, detail):
    return {"success": True, "code": "# documented\n" + code, "status_code": 200}


def test_generate_success_python(client):
    """Successful generation returns 200 with documented code."""
    with patch("backend.app.generate_comments", side_effect=_mock_success):
        resp = client.post(
            "/api/generate",
            data=json.dumps({"code": "def foo(): pass", "language": "python", "style": "google", "detail": "standard"}),
            content_type="application/json",
        )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert "code" in data


def test_generate_success_javascript(client):
    """Successful JS generation returns 200."""
    with patch("backend.app.generate_comments", side_effect=_mock_success):
        resp = client.post(
            "/api/generate",
            data=json.dumps({"code": "function foo(){}", "language": "javascript", "style": "jsdoc", "detail": "detailed"}),
            content_type="application/json",
        )
    assert resp.status_code == 200


def test_generate_success_go(client):
    """Successful Go generation returns 200."""
    with patch("backend.app.generate_comments", side_effect=_mock_success):
        resp = client.post(
            "/api/generate",
            data=json.dumps({"code": "func main() {}", "language": "go", "style": "godoc", "detail": "standard"}),
            content_type="application/json",
        )
    assert resp.status_code == 200


def test_generate_success_rust(client):
    """Successful Rust generation returns 200."""
    with patch("backend.app.generate_comments", side_effect=_mock_success):
        resp = client.post(
            "/api/generate",
            data=json.dumps({"code": "fn main() {}", "language": "rust", "style": "rustdoc", "detail": "minimal"}),
            content_type="application/json",
        )
    assert resp.status_code == 200


# ---------------------------------------------------------------------------
# POST /api/generate - Ollama errors
# ---------------------------------------------------------------------------

def test_generate_ollama_offline_returns_error(client):
    """When Ollama is offline, generate returns failure with error message."""
    def offline_result(code, language, style, detail):
        return {"success": False, "error": "Local AI is offline.", "status_code": 503}

    with patch("backend.app.generate_comments", side_effect=offline_result):
        resp = client.post(
            "/api/generate",
            data=json.dumps({"code": "x=1", "language": "python", "style": "standard", "detail": "standard"}),
            content_type="application/json",
        )
    assert not resp.get_json()["success"]
    assert "error" in resp.get_json()


# ---------------------------------------------------------------------------
# All 17 languages accepted
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("lang,style", [
    ("python", "standard"),
    ("javascript", "standard"),
    ("typescript", "standard"),
    ("java", "standard"),
    ("c", "standard"),
    ("cpp", "standard"),
    ("csharp", "standard"),
    ("go", "standard"),
    ("rust", "standard"),
    ("php", "standard"),
    ("ruby", "standard"),
    ("kotlin", "standard"),
    ("swift", "standard"),
    ("sql", "standard"),
    ("html", "standard"),
    ("css", "standard"),
    ("shell", "standard"),
])
def test_all_languages_accepted(client, lang, style):
    """Verify all 17 languages are accepted by the validation layer."""
    with patch("backend.app.generate_comments", side_effect=_mock_success):
        resp = client.post(
            "/api/generate",
            data=json.dumps({"code": "x = 1", "language": lang, "style": style, "detail": "standard"}),
            content_type="application/json",
        )
    assert resp.status_code == 200, f"Language '{lang}' was not accepted: {resp.get_json()}"
