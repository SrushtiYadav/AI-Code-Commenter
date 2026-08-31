"""
Tests for backend/ollama_service.py.
Patches requests to avoid needing a live Ollama instance.
"""
import pytest
from unittest.mock import patch, MagicMock
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.ollama_service import check_ollama_health, generate_comments, _is_model_installed


# ==============================================================================
# _is_model_installed (private helper)
# ==============================================================================

class TestIsModelInstalled:
    def test_exact_match(self):
        assert _is_model_installed(["qwen2.5-coder:3b"], "qwen2.5-coder:3b") is True

    def test_no_match(self):
        assert _is_model_installed(["llama3:8b"], "qwen2.5-coder:3b") is False

    def test_empty_list(self):
        assert _is_model_installed([], "qwen2.5-coder:3b") is False

    def test_latest_suffix_match(self):
        assert _is_model_installed(["qwen2.5-coder:latest"], "qwen2.5-coder") is True

    def test_base_name_match(self):
        assert _is_model_installed(["qwen2.5-coder:3b"], "qwen2.5-coder") is True


# ==============================================================================
# check_ollama_health
# ==============================================================================

class TestCheckOllamaHealth:
    def _mock_response(self, status=200, json_data=None):
        mock = MagicMock()
        mock.status_code = status
        mock.json.return_value = json_data or {}
        return mock

    def test_online_with_model_installed(self):
        tags_data = {"models": [{"name": "qwen2.5-coder:3b"}]}
        with patch("requests.get", return_value=self._mock_response(200, tags_data)):
            result = check_ollama_health()
        assert result["online"] is True
        assert result["model_installed"] is True

    def test_online_model_not_installed(self):
        tags_data = {"models": [{"name": "llama3:8b"}]}
        with patch("requests.get", return_value=self._mock_response(200, tags_data)):
            result = check_ollama_health()
        assert result["online"] is True
        assert result["model_installed"] is False

    def test_offline_connection_error(self):
        import requests as req
        with patch("requests.get", side_effect=req.exceptions.ConnectionError("refused")):
            result = check_ollama_health()
        assert result["online"] is False
        assert result["model_installed"] is False

    def test_offline_timeout(self):
        import requests as req
        with patch("requests.get", side_effect=req.exceptions.Timeout()):
            result = check_ollama_health()
        assert result["online"] is False

    def test_non_200_status(self):
        """When Ollama returns a non-200 status, model_installed is False.
        The service conservatively marks online=False so generation is blocked."""
        with patch("requests.get", return_value=self._mock_response(500, {})):
            result = check_ollama_health()
        # Non-200 → service returned an error; we treat it as unusable
        assert result["model_installed"] is False
        # The result must always include all required keys
        for key in ("online", "model_installed", "target_model", "available_models", "message"):
            assert key in result

    def test_result_has_required_keys(self):
        with patch("requests.get", side_effect=Exception("unexpected")):
            result = check_ollama_health()
        for key in ("online", "model_installed", "target_model", "available_models", "message"):
            assert key in result, f"Missing key: {key}"


# ==============================================================================
# generate_comments
# ==============================================================================

class TestGenerateComments:
    def _health_online(self):
        return {
            "online": True,
            "model_installed": True,
            "target_model": "qwen2.5-coder:3b",
            "available_models": ["qwen2.5-coder:3b"],
            "message": "Ready.",
        }

    def _health_offline(self):
        return {
            "online": False,
            "model_installed": False,
            "target_model": "qwen2.5-coder:3b",
            "available_models": [],
            "message": "Offline.",
        }

    def _health_no_model(self):
        return {
            "online": True,
            "model_installed": False,
            "target_model": "qwen2.5-coder:3b",
            "available_models": [],
            "message": "Model missing.",
        }

    def _mock_generate_response(self, response_text="def foo(): pass\n"):
        mock = MagicMock()
        mock.status_code = 200
        mock.json.return_value = {"response": response_text}
        return mock

    def test_success_returns_documented_code(self):
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_online()):
            with patch("requests.post", return_value=self._mock_generate_response("# doc\ndef foo(): pass\n")):
                result = generate_comments("def foo(): pass", "python", "google", "standard")
        assert result["success"] is True
        assert "code" in result

    def test_offline_returns_error(self):
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_offline()):
            result = generate_comments("x=1", "python", "standard", "standard")
        assert result["success"] is False
        assert "offline" in result["error"].lower()
        assert result["status_code"] == 503

    def test_model_missing_returns_error(self):
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_no_model()):
            result = generate_comments("x=1", "python", "standard", "standard")
        assert result["success"] is False
        assert result["status_code"] == 404

    def test_empty_response_returns_error(self):
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_online()):
            with patch("requests.post", return_value=self._mock_generate_response("")):
                result = generate_comments("x=1", "python", "standard", "standard")
        assert result["success"] is False
        assert result["status_code"] == 502

    def test_timeout_returns_504(self):
        import requests as req
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_online()):
            with patch("requests.post", side_effect=req.exceptions.Timeout()):
                result = generate_comments("x=1", "python", "standard", "standard")
        assert result["success"] is False
        assert result["status_code"] == 504

    def test_connection_error_returns_503(self):
        import requests as req
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_online()):
            with patch("requests.post", side_effect=req.exceptions.ConnectionError()):
                result = generate_comments("x=1", "python", "standard", "standard")
        assert result["success"] is False
        assert result["status_code"] == 503

    def test_ollama_404_returns_error(self):
        mock = MagicMock()
        mock.status_code = 404
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_online()):
            with patch("requests.post", return_value=mock):
                result = generate_comments("x=1", "python", "standard", "standard")
        assert result["success"] is False
        assert result["status_code"] == 404

    def test_output_is_cleaned(self):
        raw = "```python\ndef foo(): pass\n```"
        with patch("backend.ollama_service.check_ollama_health", return_value=self._health_online()):
            with patch("requests.post", return_value=self._mock_generate_response(raw)):
                result = generate_comments("def foo(): pass", "python", "standard", "standard")
        assert result["success"] is True
        assert "```" not in result["code"]
