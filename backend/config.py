"""
Centralized configuration for the AI-Powered Code Commenter and Docstring Generator.
All application settings are defined here to avoid scattering magic values.
"""
import os

# ---------------------------------------------------------------------------
# Directory Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend')

# ---------------------------------------------------------------------------
# Ollama Local AI Configuration
# ---------------------------------------------------------------------------
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.environ.get("DEFAULT_MODEL", "qwen2.5-coder:3b")

# Timeout limits (in seconds)
AI_TIMEOUT = int(os.environ.get("AI_TIMEOUT", 120))
HEALTH_CHECK_TIMEOUT = int(os.environ.get("HEALTH_CHECK_TIMEOUT", 3))

# ---------------------------------------------------------------------------
# Code Size Limits
# ---------------------------------------------------------------------------
MAX_CODE_SIZE_BYTES = 64 * 1024  # 64 KB

# ---------------------------------------------------------------------------
# Supported Languages
# Internal identifiers used throughout the backend and in API requests.
# ---------------------------------------------------------------------------
SUPPORTED_LANGUAGES = [
    "python",
    "javascript",
    "typescript",
    "java",
    "c",
    "cpp",
    "csharp",
    "go",
    "rust",
    "php",
    "ruby",
    "kotlin",
    "swift",
    "sql",
    "html",
    "css",
    "shell",
]

# ---------------------------------------------------------------------------
# Supported Documentation Styles per Language
# ---------------------------------------------------------------------------
SUPPORTED_STYLES = {
    "python":     ["standard", "google", "numpy", "detailed", "educational", "api"],
    "javascript": ["standard", "jsdoc",  "detailed", "educational", "api"],
    "typescript": ["standard", "tsdoc",  "detailed", "educational", "api"],
    "java":       ["standard", "javadoc","detailed", "educational", "api"],
    "c":          ["standard", "doxygen","detailed", "educational", "api"],
    "cpp":        ["standard", "doxygen","detailed", "educational", "api"],
    "csharp":     ["standard", "xmldoc", "detailed", "educational", "api"],
    "go":         ["standard", "godoc",  "detailed", "educational", "api"],
    "rust":       ["standard", "rustdoc","detailed", "educational", "api"],
    "php":        ["standard", "phpdoc", "detailed", "educational", "api"],
    "ruby":       ["standard", "yard",   "detailed", "educational", "api"],
    "kotlin":     ["standard", "kdoc",   "detailed", "educational", "api"],
    "swift":      ["standard", "swiftdoc","detailed", "educational", "api"],
    "sql":        ["standard", "detailed", "educational"],
    "html":       ["standard", "detailed", "educational"],
    "css":        ["standard", "detailed", "educational"],
    "shell":      ["standard", "detailed", "educational"],
}

# ---------------------------------------------------------------------------
# Supported Detail Levels
# ---------------------------------------------------------------------------
SUPPORTED_DETAILS = ["minimal", "standard", "detailed"]
