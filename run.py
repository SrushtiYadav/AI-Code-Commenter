"""
Launcher for AI-Powered Code Commenter & Docstring Generator.

Usage:
    python run.py

Opens the application at http://127.0.0.1:5000
Requires Ollama running at http://127.0.0.1:11434
"""
import sys
import os

# Ensure the project root is on the Python path so 'backend' is importable
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app import app

if __name__ == "__main__":
    print("=" * 62)
    print("  AI-Powered Code Commenter & Docstring Generator")
    print("=" * 62)
    print("  Open in your browser:  http://127.0.0.1:5000")
    print("  Local Ollama expected: http://127.0.0.1:11434")
    print("  Model required:        qwen2.5-coder:3b")
    print("-" * 62)
    print("  Press Ctrl+C to stop the server.")
    print("=" * 62)
    app.run(host="127.0.0.1", port=5000, debug=False)
