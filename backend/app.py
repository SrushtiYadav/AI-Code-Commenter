"""
Flask server for AI-Powered Code Commenter and Docstring Generator.
Serves static frontend from ../frontend and provides a clean REST API.
"""
import os
import logging
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from backend.config import FRONTEND_DIR, DEFAULT_MODEL
from backend.ollama_service import check_ollama_health, generate_comments
from backend.validators import validate_generate_request, ValidationError

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Flask Application
# ---------------------------------------------------------------------------
app = Flask(
    __name__,
    static_folder=FRONTEND_DIR,
    static_url_path="",
)

# CORS restricted to local development origins only
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://127.0.0.1:5000",
                "http://localhost:5000",
            ]
        }
    },
)


# ==============================================================================
# Frontend Routes
# ==============================================================================

@app.route("/", methods=["GET"])
def index():
    """Serve the single-page frontend application."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>", methods=["GET"])
def static_proxy(path):
    """Safely serve static assets (CSS, JS) from the frontend directory."""
    target = os.path.join(FRONTEND_DIR, path)
    if os.path.isfile(target):
        return send_from_directory(FRONTEND_DIR, path)
    # Fall back to SPA index for unknown paths
    return send_from_directory(FRONTEND_DIR, "index.html")


# ==============================================================================
# API Endpoints
# ==============================================================================

@app.route("/api/health", methods=["GET"])
def api_health():
    """
    Check connectivity to the local Ollama instance and model availability.

    Returns:
        JSON with 'status', 'ollama', 'model', and 'model_installed' fields.
    """
    health = check_ollama_health()
    is_online = health.get("online", False)
    model_installed = health.get("model_installed", False)

    return jsonify({
        "status": "ok" if (is_online and model_installed) else ("offline" if not is_online else "warning"),
        "ollama": is_online,
        "model": health.get("target_model", DEFAULT_MODEL),
        "model_installed": model_installed,
        "available_models": health.get("available_models", []),
        "message": health.get("message", ""),
    }), 200


@app.route("/api/generate", methods=["POST"])
def api_generate():
    """
    Generate comments and docstrings for the submitted source code.

    Expects JSON:
        {
            "code":     "<source code string>",
            "language": "<language identifier>",
            "style":    "<documentation style>",
            "detail":   "minimal|standard|detailed"
        }

    Returns:
        JSON with {"success": true, "code": "<documented code>"} on success,
        or {"success": false, "error": "<message>"} on failure.
    """
    if not request.is_json:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    data = request.get_json(silent=True) or {}

    # --- Validate all inputs via the validators module ---
    try:
        validated = validate_generate_request(data)
    except ValidationError as exc:
        return jsonify({"success": False, "error": exc.message}), 400

    # --- Delegate to Ollama service (plain text processing only - never executed) ---
    result = generate_comments(
        code=validated["code"],
        language=validated["language"],
        style=validated["style"],
        detail=validated["detail"],
    )

    status_code = result.get("status_code", 500)

    if result.get("success"):
        return jsonify({"success": True, "code": result.get("code", "")}), 200

    return jsonify({"success": False, "error": result.get("error", "Documentation generation failed.")}), status_code


# ==============================================================================
# Error Handlers (prevent leaking stack traces or system info)
# ==============================================================================

@app.errorhandler(400)
def bad_request(e):
    desc = getattr(e, "description", "Invalid request.")
    return jsonify({"success": False, "error": f"Bad Request: {desc}"}), 400


@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "error": "The requested resource was not found."}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"success": False, "error": "Method Not Allowed."}), 405


@app.errorhandler(500)
def internal_error(e):
    logger.error("Internal server error: %s", e)
    return jsonify({"success": False, "error": "An internal server error occurred. Please try again."}), 500


@app.errorhandler(Exception)
def unhandled_exception(e):
    logger.error("Unhandled exception: %s", e, exc_info=True)
    return jsonify({"success": False, "error": "An unexpected error occurred."}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
