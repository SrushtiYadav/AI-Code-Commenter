# AI-Powered Code Commenter & Docstring Generator

A professional, zero-cost developer tool that automatically generates accurate
comments, docstrings, and API documentation for source code using a **100% local**
Ollama AI model — no cloud APIs, no subscriptions, no API keys.

---

## Features

- **17 Programming Languages** — Python, JavaScript, TypeScript, Java, C, C++, C#,
  Go, Rust, PHP, Ruby, Kotlin, Swift, SQL, HTML, CSS, Shell/Bash
- **Language-native documentation styles** — PEP 257, Google, NumPy, JSDoc, TSDoc,
  Javadoc, Doxygen, XML Doc Comments, GoDoc, Rustdoc, PHPDoc, YARD, KDoc, Swift doc
- **3 Detail Levels** — Minimal, Standard, Detailed
- **Monaco Editor** with syntax highlighting for all 17 languages (automatic fallback
  to a textarea editor when offline)
- **Zero cloud dependency** — all AI inference runs locally via Ollama
- **Code is never executed** — plain text only, no `eval()`, no `exec()`, no subprocess
- Copy, Download, or Replace-Input with the documented output
- Dark / Light theme with persistence
- Keyboard shortcut: `Ctrl+Enter` to generate

---

## Requirements

| Dependency | Version |
|---|---|
| Python | 3.9+ |
| Flask | 3.0+ |
| Flask-CORS | 4.0+ |
| requests | 2.31+ |
| Ollama | Latest |

---

## Ollama Setup (required)

### 1. Install Ollama

Download from: <https://ollama.com/download>

### 2. Start the Ollama service

```bash
ollama serve
```

### 3. Pull the default model

```bash
ollama pull qwen2.5-coder:3b
```

This downloads approximately **2 GB** of model weights. Only done once.

---

## Installation & Running

### 1. Install Python dependencies

```bash
pip install -r backend/requirements.txt
```

### 2. Start the application

```bash
python run.py
```

### 3. Open in your browser

```
http://127.0.0.1:5000
```

---

## Project Structure

```
AI-Code-Commenter/
├── backend/
│   ├── __init__.py          # Python package marker
│   ├── app.py               # Flask application & API routes
│   ├── config.py            # Centralized configuration
│   ├── ollama_service.py    # Ollama HTTP client
│   ├── prompt_templates.py  # Prompt engineering & output cleaning
│   ├── validators.py        # Input validation
│   ├── requirements.txt     # Python dependencies
│   └── tests/
│       ├── __init__.py
│       ├── test_api.py           # Flask endpoint tests
│       ├── test_ollama_service.py# Ollama service tests
│       ├── test_validators.py    # Validation tests
│       └── test_prompts.py       # Prompt & cleaner tests
│
├── frontend/
│   ├── index.html           # Single-page application
│   ├── style.css            # VS Code-inspired dark/light theme
│   └── app.js               # Full frontend logic (17 languages)
│
├── run.py                   # Application launcher
├── .gitignore
└── README.md
```

---

## API Reference

### `GET /api/health`

Returns Ollama connectivity and model availability.

```json
{
  "status": "ok",
  "ollama": true,
  "model": "qwen2.5-coder:3b",
  "model_installed": true
}
```

### `POST /api/generate`

Generates documented source code.

**Request:**
```json
{
  "code":     "<source code string>",
  "language": "python",
  "style":    "google",
  "detail":   "standard"
}
```

**Success response:**
```json
{
  "success": true,
  "code": "<documented source code>"
}
```

**Error response:**
```json
{
  "success": false,
  "error": "Human-readable error message."
}
```

### Supported `language` values

`python` `javascript` `typescript` `java` `c` `cpp` `csharp`
`go` `rust` `php` `ruby` `kotlin` `swift` `sql` `html` `css` `shell`

### Supported `detail` values

`minimal` `standard` `detailed`

---

## Running Tests

```bash
pytest backend/tests/ -v
```

All tests run without a live Ollama instance (Ollama calls are mocked).

---

## Configuration

Edit `backend/config.py` to change defaults, or set environment variables:

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama server address |
| `DEFAULT_MODEL` | `qwen2.5-coder:3b` | AI model to use |
| `AI_TIMEOUT` | `120` | Generation timeout (seconds) |
| `HEALTH_CHECK_TIMEOUT` | `3` | Health check timeout (seconds) |

---

## Security Notes

- User-submitted code is **never executed**, compiled, or interpreted
- Code is sent as plain text to the local Ollama instance only
- No external network calls are made (except loading Monaco Editor from CDN)
- No user data is persisted or stored
- Stack traces and system paths are never exposed in API responses

---

## License

MIT
