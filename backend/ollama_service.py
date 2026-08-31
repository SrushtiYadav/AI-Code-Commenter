"""
Service layer for communicating with the local Ollama instance.
All communication is plain text; user code is never executed.
"""
import logging
import requests

from backend.config import (
    OLLAMA_BASE_URL,
    DEFAULT_MODEL,
    AI_TIMEOUT,
    HEALTH_CHECK_TIMEOUT,
)
from backend.prompt_templates import build_prompt, clean_ai_output

logger = logging.getLogger(__name__)


def check_ollama_health() -> dict:
    """
    Check whether the local Ollama instance is running and whether the
    target model is installed.

    Returns:
        Dictionary with keys:
            online (bool): True if Ollama HTTP server is reachable.
            model_installed (bool): True if DEFAULT_MODEL is available.
            target_model (str): The configured model name.
            available_models (list[str]): Names of all installed models.
            message (str): Human-readable status description.
    """
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags"
    try:
        response = requests.get(url, timeout=HEALTH_CHECK_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            models_list = data.get("models", [])
            model_names = [
                m.get("name", "") for m in models_list if isinstance(m, dict)
            ]

            model_installed = _is_model_installed(model_names, DEFAULT_MODEL)

            return {
                "online": True,
                "model_installed": model_installed,
                "target_model": DEFAULT_MODEL,
                "available_models": model_names,
                "message": (
                    "Ollama is running and ready."
                    if model_installed
                    else f"Model '{DEFAULT_MODEL}' is not installed. Run: ollama pull {DEFAULT_MODEL}"
                ),
            }

        logger.warning("Ollama /api/tags returned HTTP %s", response.status_code)
        return _offline_result(f"Ollama returned unexpected status code {response.status_code}.")

    except requests.exceptions.Timeout:
        logger.warning("Ollama health check timed out.")
        return _offline_result("Connection to Ollama timed out.")

    except (requests.exceptions.ConnectionError, requests.exceptions.RequestException) as exc:
        logger.info("Ollama is unreachable: %s", exc)
        return _offline_result("Local AI (Ollama) is offline or unreachable.")

    except Exception as exc:  # pragma: no cover
        logger.error("Unexpected error during health check: %s", exc)
        return _offline_result("An unexpected error occurred while checking Ollama.")


def generate_comments(code: str, language: str, style: str, detail: str) -> dict:
    """
    Send source code to local Ollama and return documented source code.

    Args:
        code: Source code string to document. Treated as plain text; never executed.
        language: Normalized language identifier (e.g. 'python', 'go').
        style: Documentation style identifier (e.g. 'google', 'jsdoc').
        detail: Detail level ('minimal', 'standard', 'detailed').

    Returns:
        On success: {"success": True, "code": "<documented code>", "status_code": 200}
        On failure: {"success": False, "error": "<message>", "status_code": <int>}
    """
    # Verify Ollama is available before attempting generation
    health = check_ollama_health()
    if not health["online"]:
        return _error_result(
            "Local AI is offline. Please ensure Ollama is running at http://127.0.0.1:11434.",
            503,
        )

    if not health["model_installed"]:
        return _error_result(
            f"Model '{DEFAULT_MODEL}' is not installed. "
            f"Please run: ollama pull {DEFAULT_MODEL}",
            404,
        )

    prompt = build_prompt(code, language, style, detail)

    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    payload = {
        "model": DEFAULT_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "top_p": 0.95,
        },
    }

    try:
        response = requests.post(url, json=payload, timeout=AI_TIMEOUT)

        if response.status_code == 200:
            raw_code = response.json().get("response", "")
            if not raw_code.strip():
                return _error_result("The local AI returned an empty response. Please try again.", 502)

            return {"success": True, "code": clean_ai_output(raw_code), "status_code": 200}

        if response.status_code == 404:
            return _error_result(
                f"Model '{DEFAULT_MODEL}' not found in Ollama. Run: ollama pull {DEFAULT_MODEL}", 404
            )

        logger.error("Ollama /api/generate returned HTTP %s", response.status_code)
        return _error_result(
            f"Local AI service returned an unexpected error (HTTP {response.status_code}).", 502
        )

    except requests.exceptions.Timeout:
        logger.warning("Ollama generation timed out after %s seconds.", AI_TIMEOUT)
        return _error_result(
            f"AI generation timed out after {AI_TIMEOUT} seconds. "
            "Try documenting a smaller code block.",
            504,
        )

    except (requests.exceptions.ConnectionError, requests.exceptions.RequestException):
        logger.warning("Connection to Ollama lost during generation.")
        return _error_result(
            "Connection to local Ollama was lost. Please verify Ollama is still running.", 503
        )

    except Exception as exc:
        logger.error("Unexpected error in generate_comments: %s", exc)
        return _error_result("An unexpected error occurred while generating documentation.", 500)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _is_model_installed(model_names: list, target: str) -> bool:
    """Return True if the target model name appears in the installed model list."""
    for name in model_names:
        # Exact match or match with :latest suffix
        if name == target or name == f"{target}:latest" or name.startswith(f"{target}:"):
            return True
        # Also handle case where target has an explicit tag and name matches base
        base = target.split(":")[0]
        if name == base or name.startswith(f"{base}:"):
            return True
    return False


def _offline_result(message: str) -> dict:
    """Build a standard offline/unreachable health result dictionary."""
    return {
        "online": False,
        "model_installed": False,
        "target_model": DEFAULT_MODEL,
        "available_models": [],
        "message": message,
    }


def _error_result(message: str, status_code: int) -> dict:
    """Build a standard generation error result dictionary."""
    return {"success": False, "error": message, "status_code": status_code}
