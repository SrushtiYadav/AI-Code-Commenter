"use strict";

// =============================================================================
// Configuration
// =============================================================================
const CONFIG = {
    HEALTH_ENDPOINT:    "/api/health",
    GENERATE_ENDPOINT:  "/api/generate",
    MAX_CODE_BYTES:     64 * 1024,
    DEFAULT_MODEL:      "qwen2.5-coder:3b",
    MONACO_CDN:         "https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.45.0/min/vs",
    MONACO_TIMEOUT_MS:  4000,
    HEALTH_INTERVAL_MS: 18000,
};

// =============================================================================
// Language Definitions
// =============================================================================

/** Maps internal language IDs -> Monaco Editor language strings. */
const MONACO_LANGUAGE_MAP = {
    python:     "python",
    javascript: "javascript",
    typescript: "typescript",
    java:       "java",
    c:          "c",
    cpp:        "cpp",
    csharp:     "csharp",
    go:         "go",
    rust:       "rust",
    php:        "php",
    ruby:       "ruby",
    kotlin:     "kotlin",
    swift:      "swift",
    sql:        "sql",
    html:       "html",
    css:        "css",
    shell:      "shell",
};

/** Human-readable display names for each language. */
const LANGUAGE_LABELS = {
    python:     "Python",
    javascript: "JavaScript",
    typescript: "TypeScript",
    java:       "Java",
    c:          "C",
    cpp:        "C++",
    csharp:     "C#",
    go:         "Go",
    rust:       "Rust",
    php:        "PHP",
    ruby:       "Ruby",
    kotlin:     "Kotlin",
    swift:      "Swift",
    sql:        "SQL",
    html:       "HTML",
    css:        "CSS",
    shell:      "Shell / Bash",
};

/** File extension for downloads per language. */
const FILE_EXTENSIONS = {
    python:     "py",
    javascript: "js",
    typescript: "ts",
    java:       "java",
    c:          "c",
    cpp:        "cpp",
    csharp:     "cs",
    go:         "go",
    rust:       "rs",
    php:        "php",
    ruby:       "rb",
    kotlin:     "kt",
    swift:      "swift",
    sql:        "sql",
    html:       "html",
    css:        "css",
    shell:      "sh",
};

/**
 * Documentation style options per language.
 * value must match backend SUPPORTED_STYLES identifiers exactly.
 */
const STYLES_BY_LANGUAGE = {
    python: [
        { value: "standard",    label: "Standard (PEP 257)" },
        { value: "google",      label: "Google Style" },
        { value: "numpy",       label: "NumPy Style" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    javascript: [
        { value: "standard",    label: "Standard" },
        { value: "jsdoc",       label: "JSDoc" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    typescript: [
        { value: "standard",    label: "Standard" },
        { value: "tsdoc",       label: "TSDoc" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    java: [
        { value: "standard",    label: "Standard" },
        { value: "javadoc",     label: "Javadoc" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    c: [
        { value: "standard",    label: "Standard" },
        { value: "doxygen",     label: "Doxygen" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    cpp: [
        { value: "standard",    label: "Standard" },
        { value: "doxygen",     label: "Doxygen" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    csharp: [
        { value: "standard",    label: "Standard" },
        { value: "xmldoc",      label: "XML Doc Comments" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    go: [
        { value: "standard",    label: "Standard" },
        { value: "godoc",       label: "GoDoc" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    rust: [
        { value: "standard",    label: "Standard" },
        { value: "rustdoc",     label: "Rustdoc" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    php: [
        { value: "standard",    label: "Standard" },
        { value: "phpdoc",      label: "PHPDoc" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    ruby: [
        { value: "standard",    label: "Standard" },
        { value: "yard",        label: "YARD" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    kotlin: [
        { value: "standard",    label: "Standard" },
        { value: "kdoc",        label: "KDoc" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    swift: [
        { value: "standard",    label: "Standard" },
        { value: "swiftdoc",    label: "Swift Doc Comments" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
        { value: "api",         label: "API Documentation" },
    ],
    sql: [
        { value: "standard",    label: "Standard SQL Comments" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
    ],
    html: [
        { value: "standard",    label: "Standard HTML Comments" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
    ],
    css: [
        { value: "standard",    label: "Standard CSS Comments" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
    ],
    shell: [
        { value: "standard",    label: "Standard Shell Comments" },
        { value: "detailed",    label: "Detailed Comments" },
        { value: "educational", label: "Educational" },
    ],
};

// =============================================================================
// Code Samples
// =============================================================================
const SAMPLES = {
    python: `def calculate_statistics(data, threshold=0.0):
    if not data:
        raise ValueError("Data list cannot be empty")

    filtered = [x for x in data if x >= threshold]
    if not filtered:
        return 0.0, 0.0, 0.0

    total = sum(filtered)
    mean = total / len(filtered)
    variance = sum((x - mean) ** 2 for x in filtered) / len(filtered)
    std_dev = variance ** 0.5

    return mean, variance, std_dev


class CacheManager:
    def __init__(self, capacity=100):
        self.capacity = capacity
        self.cache = {}
        self.access_order = []

    def get(self, key):
        if key in self.cache:
            self.access_order.remove(key)
            self.access_order.append(key)
            return self.cache[key]
        return None

    def put(self, key, value):
        if key in self.cache:
            self.access_order.remove(key)
        elif len(self.cache) >= self.capacity:
            oldest = self.access_order.pop(0)
            del self.cache[oldest]
        self.cache[key] = value
        self.access_order.append(key)
`,
    javascript: `function processOrders(orders, discountThreshold = 100) {
    if (!Array.isArray(orders) || orders.length === 0) {
        return { totalRevenue: 0, itemsProcessed: 0, discountedOrders: [] };
    }

    let totalRevenue = 0;
    let itemsProcessed = 0;
    const discountedOrders = [];

    for (const order of orders) {
        let orderTotal = order.items.reduce(
            (sum, item) => sum + item.price * item.quantity, 0
        );
        itemsProcessed += order.items.length;

        if (orderTotal >= discountThreshold) {
            orderTotal *= 0.9;
            discountedOrders.push({ id: order.id, finalAmount: orderTotal });
        }
        totalRevenue += orderTotal;
    }

    return { totalRevenue, itemsProcessed, discountedOrders };
}

class EventEmitter {
    constructor() { this.events = {}; }

    on(eventName, listener) {
        if (!this.events[eventName]) this.events[eventName] = [];
        this.events[eventName].push(listener);
    }

    emit(eventName, ...args) {
        const listeners = this.events[eventName];
        if (listeners) listeners.forEach(fn => fn(...args));
    }
}
`,
    go: `package main

import (
    "errors"
    "math"
)

type Point struct {
    X float64
    Y float64
}

func NewPoint(x, y float64) Point {
    return Point{X: x, Y: y}
}

func (p Point) Distance(other Point) float64 {
    dx := p.X - other.X
    dy := p.Y - other.Y
    return math.Sqrt(dx*dx + dy*dy)
}

func FindClosestPair(points []Point) (Point, Point, error) {
    if len(points) < 2 {
        return Point{}, Point{}, errors.New("at least two points required")
    }
    minDist := math.MaxFloat64
    var p1, p2 Point
    for i := 0; i < len(points); i++ {
        for j := i + 1; j < len(points); j++ {
            d := points[i].Distance(points[j])
            if d < minDist {
                minDist = d
                p1, p2 = points[i], points[j]
            }
        }
    }
    return p1, p2, nil
}
`,
    rust: `use std::collections::HashMap;

#[derive(Debug, Clone)]
pub struct WordCounter {
    counts: HashMap<String, usize>,
}

impl WordCounter {
    pub fn new() -> Self {
        WordCounter { counts: HashMap::new() }
    }

    pub fn add_text(&mut self, text: &str) {
        for word in text.split_whitespace() {
            let clean: String = word
                .chars()
                .filter(|c| c.is_alphabetic())
                .map(|c| c.to_lowercase().next().unwrap())
                .collect();
            if !clean.is_empty() {
                *self.counts.entry(clean).or_insert(0) += 1;
            }
        }
    }

    pub fn top_words(&self, n: usize) -> Vec<(&String, &usize)> {
        let mut pairs: Vec<_> = self.counts.iter().collect();
        pairs.sort_by(|a, b| b.1.cmp(a.1));
        pairs.truncate(n);
        pairs
    }

    pub fn total_unique_words(&self) -> usize {
        self.counts.len()
    }
}
`,
    java: `import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public class LinkedList<T> {
    private Node<T> head;
    private int size;

    private static class Node<T> {
        T data;
        Node<T> next;
        Node(T data) { this.data = data; }
    }

    public void addFirst(T data) {
        Node<T> node = new Node<>(data);
        node.next = head;
        head = node;
        size++;
    }

    public void addLast(T data) {
        Node<T> node = new Node<>(data);
        if (head == null) { head = node; }
        else {
            Node<T> cur = head;
            while (cur.next != null) cur = cur.next;
            cur.next = node;
        }
        size++;
    }

    public Optional<T> removeFirst() {
        if (head == null) return Optional.empty();
        T data = head.data;
        head = head.next;
        size--;
        return Optional.of(data);
    }

    public int size() { return size; }

    public List<T> toList() {
        List<T> result = new ArrayList<>();
        Node<T> cur = head;
        while (cur != null) { result.add(cur.data); cur = cur.next; }
        return result;
    }
}
`,
};

// =============================================================================
// Application State
// =============================================================================
let appState = {
    isMonacoReady:  false,
    inputEditor:    null,
    outputEditor:   null,
    ollamaOnline:   false,
    modelInstalled: false,
    isGenerating:   false,
    theme:          "dark",
};

// =============================================================================
// DOM References
// =============================================================================
const DOM = {
    statusPill:      document.getElementById("ai-status-pill"),
    statusText:      document.getElementById("status-text"),
    statusBanner:    document.getElementById("status-banner"),
    bannerTitle:     document.getElementById("banner-title"),
    bannerMsg:       document.getElementById("banner-msg"),
    bannerIcon:      document.getElementById("banner-icon"),
    btnBannerPull:   document.getElementById("btn-banner-pull"),
    btnBannerRetry:  document.getElementById("btn-banner-retry"),
    btnSetupModal:   document.getElementById("btn-setup-modal"),
    btnThemeToggle:  document.getElementById("btn-theme-toggle"),
    themeIcon:       document.getElementById("theme-icon"),
    selectLanguage:  document.getElementById("select-language"),
    selectStyle:     document.getElementById("select-style"),
    selectDetail:    document.getElementById("select-detail"),
    sampleBtnGroup:  document.getElementById("sample-btn-group"),
    btnReplace:      document.getElementById("btn-replace"),
    btnClear:        document.getElementById("btn-clear"),
    btnGenerate:     document.getElementById("btn-generate"),
    generateIcon:    document.getElementById("generate-icon"),
    generateText:    document.getElementById("generate-text"),
    inputLangBadge:        document.getElementById("input-lang-badge"),
    inputCharCount:        document.getElementById("input-char-count"),
    outputStatusBadge:     document.getElementById("output-status-badge"),
    btnCopy:               document.getElementById("btn-copy"),
    btnDownload:           document.getElementById("btn-download"),
    monacoInputContainer:  document.getElementById("monaco-input-container"),
    monacoOutputContainer: document.getElementById("monaco-output-container"),
    fallbackInputContainer:  document.getElementById("fallback-input-container"),
    fallbackOutputContainer: document.getElementById("fallback-output-container"),
    fallbackInput:           document.getElementById("fallback-input"),
    fallbackOutput:          document.getElementById("fallback-output"),
    inputLineGutter:         document.getElementById("input-line-gutter"),
    outputLineGutter:        document.getElementById("output-line-gutter"),
    offlineEditorNotice:     document.getElementById("offline-editor-notice"),
    setupModal:      document.getElementById("setup-modal"),
    btnCloseModal:   document.getElementById("btn-close-modal"),
    btnModalDismiss: document.getElementById("btn-modal-dismiss"),
    btnModalTest:    document.getElementById("btn-modal-test"),
    toastContainer:  document.getElementById("toast-container"),
    footerConnection:document.getElementById("footer-connection"),
};

// =============================================================================
// Initialization
// =============================================================================
document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    populateStyles();
    initEventListeners();
    initEditor();
    checkHealth();
    setInterval(checkHealth, CONFIG.HEALTH_INTERVAL_MS);
});

// =============================================================================
// Theme
// =============================================================================
function initTheme() {
    const saved = localStorage.getItem("ai_commenter_theme") || "dark";
    applyTheme(saved);
}

function applyTheme(theme) {
    appState.theme = theme;
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("ai_commenter_theme", theme);
    if (DOM.themeIcon) DOM.themeIcon.textContent = theme === "dark" ? "\uD83C\uDF19" : "\u2600\uFE0F";
    if (appState.isMonacoReady && window.monaco) {
        monaco.editor.setTheme(theme === "dark" ? "vs-dark" : "vs");
    }
}

// =============================================================================
// Monaco Editor (with graceful fallback to textarea)
// =============================================================================
function initEditor() {
    let monacoLoaded = false;

    const timeoutId = setTimeout(() => {
        if (!monacoLoaded) {
            console.warn("Monaco CDN timed out. Using fallback editor.");
            activateFallbackEditor();
        }
    }, CONFIG.MONACO_TIMEOUT_MS);

    const script = document.createElement("script");
    script.src = CONFIG.MONACO_CDN + "/loader.js";
    script.async = true;

    script.onload = () => {
        monacoLoaded = true;
        clearTimeout(timeoutId);
        try {
            window.require.config({ paths: { vs: CONFIG.MONACO_CDN } });
            window.require(["vs/editor/editor.main"], () => createMonacoEditors());
        } catch (err) {
            console.warn("Monaco init error:", err);
            activateFallbackEditor();
        }
    };

    script.onerror = () => {
        clearTimeout(timeoutId);
        activateFallbackEditor();
    };

    document.head.appendChild(script);
}

function createMonacoEditors() {
    try {
        const editorTheme = appState.theme === "dark" ? "vs-dark" : "vs";
        const lang = DOM.selectLanguage.value;
        const monacoLang = MONACO_LANGUAGE_MAP[lang] || "plaintext";

        const commonOpts = {
            theme: editorTheme,
            fontSize: 13,
            fontFamily: "'Fira Code', 'Cascadia Code', Consolas, monospace",
            lineNumbers: "on",
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 4,
            insertSpaces: true,
            renderWhitespace: "selection",
            smoothScrolling: true,
            padding: { top: 10, bottom: 10 },
            folding: true,
        };

        appState.inputEditor = monaco.editor.create(DOM.monacoInputContainer, {
            ...commonOpts,
            value: SAMPLES[lang] || SAMPLES.python,
            language: monacoLang,
            readOnly: false,
        });

        appState.outputEditor = monaco.editor.create(DOM.monacoOutputContainer, {
            ...commonOpts,
            value: "",
            language: monacoLang,
            readOnly: true,
        });

        appState.inputEditor.onDidChangeModelContent(() => updateCodeMetrics());
        appState.isMonacoReady = true;
        updateCodeMetrics();
    } catch (e) {
        console.error("Monaco create failed:", e);
        activateFallbackEditor();
    }
}

function activateFallbackEditor() {
    appState.isMonacoReady = false;
    DOM.monacoInputContainer.classList.add("hidden");
    DOM.monacoOutputContainer.classList.add("hidden");
    DOM.fallbackInputContainer.classList.remove("hidden");
    DOM.fallbackOutputContainer.classList.remove("hidden");
    DOM.offlineEditorNotice.classList.remove("hidden");

    const lang = DOM.selectLanguage.value;
    DOM.fallbackInput.value = SAMPLES[lang] || SAMPLES.python;
    updateFallbackGutter(DOM.fallbackInput, DOM.inputLineGutter);
    updateCodeMetrics();

    DOM.fallbackInput.addEventListener("input", () => {
        updateFallbackGutter(DOM.fallbackInput, DOM.inputLineGutter);
        updateCodeMetrics();
    });
    DOM.fallbackInput.addEventListener("scroll", () => {
        DOM.inputLineGutter.scrollTop = DOM.fallbackInput.scrollTop;
    });
    DOM.fallbackOutput.addEventListener("scroll", () => {
        DOM.outputLineGutter.scrollTop = DOM.fallbackOutput.scrollTop;
    });
    DOM.fallbackInput.addEventListener("keydown", (e) => {
        if (e.key === "Tab") {
            e.preventDefault();
            const s = DOM.fallbackInput.selectionStart;
            const end = DOM.fallbackInput.selectionEnd;
            DOM.fallbackInput.value =
                DOM.fallbackInput.value.substring(0, s) + "    " + DOM.fallbackInput.value.substring(end);
            DOM.fallbackInput.selectionStart = DOM.fallbackInput.selectionEnd = s + 4;
            updateFallbackGutter(DOM.fallbackInput, DOM.inputLineGutter);
            updateCodeMetrics();
        }
    });
}

function updateFallbackGutter(textarea, gutter) {
    const count = (textarea.value.match(/\n/g) || []).length + 1;
    const lines = [];
    for (let i = 1; i <= count; i++) lines.push(i);
    gutter.textContent = lines.join("\n");
}

// =============================================================================
// Editor Unified API
// =============================================================================
function getCodeInput() {
    if (appState.isMonacoReady && appState.inputEditor) return appState.inputEditor.getValue();
    return DOM.fallbackInput.value;
}

function setCodeInput(val) {
    if (appState.isMonacoReady && appState.inputEditor) {
        appState.inputEditor.setValue(val);
    } else {
        DOM.fallbackInput.value = val;
        updateFallbackGutter(DOM.fallbackInput, DOM.inputLineGutter);
    }
    updateCodeMetrics();
}

function getCodeOutput() {
    if (appState.isMonacoReady && appState.outputEditor) return appState.outputEditor.getValue();
    return DOM.fallbackOutput.value;
}

function setCodeOutput(val) {
    if (appState.isMonacoReady && appState.outputEditor) {
        appState.outputEditor.setValue(val);
    } else {
        DOM.fallbackOutput.value = val;
        updateFallbackGutter(DOM.fallbackOutput, DOM.outputLineGutter);
    }
    const has = val && val.trim().length > 0;
    DOM.btnCopy.disabled     = !has;
    DOM.btnDownload.disabled = !has;
    DOM.btnReplace.disabled  = !has;
}

function setEditorLanguage(lang) {
    const monacoLang = MONACO_LANGUAGE_MAP[lang] || "plaintext";
    if (appState.isMonacoReady && window.monaco) {
        if (appState.inputEditor)  monaco.editor.setModelLanguage(appState.inputEditor.getModel(), monacoLang);
        if (appState.outputEditor) monaco.editor.setModelLanguage(appState.outputEditor.getModel(), monacoLang);
    }
    DOM.inputLangBadge.textContent = LANGUAGE_LABELS[lang] || lang;
}

function updateCodeMetrics() {
    const text = getCodeInput();
    const bytes = new Blob([text]).size;
    DOM.inputCharCount.textContent = `${(bytes / 1024).toFixed(1)} KB / 64 KB  (${text.length} chars)`;
    DOM.inputCharCount.style.color = bytes > CONFIG.MAX_CODE_BYTES ? "var(--danger)" : "var(--text-muted)";
}

// =============================================================================
// Style Selector
// =============================================================================
function populateStyles() {
    const lang   = DOM.selectLanguage.value;
    const styles = STYLES_BY_LANGUAGE[lang] || STYLES_BY_LANGUAGE.python;
    DOM.selectStyle.innerHTML = "";
    styles.forEach((item, i) => {
        const opt = document.createElement("option");
        opt.value = item.value;
        opt.textContent = item.label;
        if (i === 0) opt.selected = true;
        DOM.selectStyle.appendChild(opt);
    });
}

function handleLanguageChange() {
    const lang = DOM.selectLanguage.value;
    populateStyles();
    setEditorLanguage(lang);
}

// =============================================================================
// Health Check
// =============================================================================
async function checkHealth() {
    setHealthState("checking");
    try {
        const resp = await fetch(CONFIG.HEALTH_ENDPOINT, { cache: "no-store" });
        const data = await resp.json();
        appState.ollamaOnline   = data.ollama === true;
        appState.modelInstalled = data.model_installed === true;

        if (!appState.ollamaOnline)       setHealthState("offline");
        else if (!appState.modelInstalled) setHealthState("warning", data.model || CONFIG.DEFAULT_MODEL);
        else                               setHealthState("online",  data.model || CONFIG.DEFAULT_MODEL);
    } catch (err) {
        console.warn("Health check error:", err);
        appState.ollamaOnline   = false;
        appState.modelInstalled = false;
        setHealthState("offline");
    }
}

function setHealthState(state, modelName) {
    const model = modelName || CONFIG.DEFAULT_MODEL;
    DOM.statusPill.className   = "status-pill";
    DOM.statusBanner.className = "status-banner";

    if (state === "checking") {
        DOM.statusPill.classList.add("status-checking");
        DOM.statusText.textContent = "Checking Local AI\u2026";
        return;
    }
    if (state === "online") {
        DOM.statusPill.classList.add("status-online");
        DOM.statusText.textContent = `Ollama Ready (${model})`;
        DOM.statusBanner.classList.add("hidden");
        DOM.footerConnection.textContent = `Ollama: Online \u2014 ${model}`;
    } else if (state === "warning") {
        DOM.statusPill.classList.add("status-warning");
        DOM.statusText.textContent = "Model not installed.";
        DOM.bannerTitle.textContent = "Model not installed.";
        DOM.bannerMsg.innerHTML = `Model <code>${model}</code> is required. Run: <code>ollama pull ${model}</code>`;
        DOM.bannerIcon.textContent = "\u26A0\uFE0F";
        DOM.btnBannerPull.classList.remove("hidden");
        DOM.statusBanner.classList.remove("hidden");
        DOM.statusBanner.classList.add("warning");
        DOM.footerConnection.textContent = "Ollama: Online (Model Missing)";
    } else {
        DOM.statusPill.classList.add("status-offline");
        DOM.statusText.textContent  = "Local AI is offline.";
        DOM.bannerTitle.textContent = "Local AI is offline.";
        DOM.bannerMsg.innerHTML = `Ensure Ollama is running at <code>http://127.0.0.1:11434</code> with model <code>${model}</code>.`;
        DOM.bannerIcon.textContent = "\uD83D\uDD0C";
        DOM.btnBannerPull.classList.add("hidden");
        DOM.statusBanner.classList.remove("hidden");
        DOM.footerConnection.textContent = "Ollama: Offline";
    }
}

// =============================================================================
// Generate Documentation
// =============================================================================
async function handleGenerate() {
    if (appState.isGenerating) return;

    const code     = getCodeInput();
    const language = DOM.selectLanguage.value;
    const style    = DOM.selectStyle.value;
    const detail   = DOM.selectDetail.value;

    if (!code || !code.trim()) {
        showToast("Please enter some source code to document.", "error");
        return;
    }
    if (new Blob([code]).size > CONFIG.MAX_CODE_BYTES) {
        showToast(`Code exceeds the 64 KB limit. Please reduce its size.`, "error");
        return;
    }

    setGeneratingState(true);
    try {
        const resp = await fetch(CONFIG.GENERATE_ENDPOINT, {
            method:  "POST",
            headers: { "Content-Type": "application/json" },
            body:    JSON.stringify({ code, language, style, detail }),
        });

        const data = await resp.json();

        if (resp.ok && data.success) {
            setCodeOutput(data.code);
            DOM.outputStatusBadge.className   = "badge badge-success";
            DOM.outputStatusBadge.textContent = "Completed";
            showToast(`Documentation generated for ${LANGUAGE_LABELS[language] || language}!`, "success");
        } else {
            showToast(data.error || "Failed to generate documentation.", "error");
            DOM.outputStatusBadge.className   = "badge badge-idle";
            DOM.outputStatusBadge.textContent = "Error";
        }
    } catch (err) {
        console.error("Generate error:", err);
        showToast("Cannot reach the local server. Ensure the Flask backend is running on port 5000.", "error");
        DOM.outputStatusBadge.className   = "badge badge-idle";
        DOM.outputStatusBadge.textContent = "Error";
    } finally {
        setGeneratingState(false);
    }
}

function setGeneratingState(active) {
    appState.isGenerating = active;
    DOM.btnGenerate.disabled = active;
    if (active) {
        DOM.generateIcon.textContent  = "\u23F3";
        DOM.generateText.textContent  = "Generating\u2026";
        DOM.outputStatusBadge.className   = "badge badge-loading";
        DOM.outputStatusBadge.textContent = "Documenting\u2026";
    } else {
        DOM.generateIcon.textContent = "\u26A1";
        DOM.generateText.textContent = "Generate Documentation";
    }
}

// =============================================================================
// Action Handlers
// =============================================================================
function handleCopy() {
    const text = getCodeOutput();
    if (!text) return;
    navigator.clipboard.writeText(text).then(() => {
        showToast("Documented code copied to clipboard!", "success");
        const span = DOM.btnCopy.querySelector("#copy-btn-text");
        if (span) {
            const orig = span.textContent;
            span.textContent = "Copied!";
            setTimeout(() => { span.textContent = orig; }, 2000);
        }
    }).catch(() => showToast("Failed to copy to clipboard.", "error"));
}

function handleDownload() {
    const text = getCodeOutput();
    if (!text) return;
    const lang     = DOM.selectLanguage.value;
    const ext      = FILE_EXTENSIONS[lang] || "txt";
    const filename = `documented_code.${ext}`;
    const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement("a");
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click();
    document.body.removeChild(a); URL.revokeObjectURL(url);
    showToast(`Downloaded: ${filename}`, "info");
}

function handleReplace() {
    const output = getCodeOutput();
    if (!output) return;
    setCodeInput(output);
    setCodeOutput("");
    DOM.outputStatusBadge.className   = "badge badge-idle";
    DOM.outputStatusBadge.textContent = "Ready";
    showToast("Input replaced with documented code.", "success");
}

function handleClear() {
    setCodeInput("");
    setCodeOutput("");
    DOM.outputStatusBadge.className   = "badge badge-idle";
    DOM.outputStatusBadge.textContent = "Ready";
    showToast("Editors cleared.", "info");
}

function loadSample(lang) {
    const sample = SAMPLES[lang];
    if (!sample) {
        showToast(`No sample available for ${LANGUAGE_LABELS[lang] || lang}.`, "info");
        return;
    }
    DOM.selectLanguage.value = lang;
    handleLanguageChange();
    setCodeInput(sample);
    setCodeOutput("");
    DOM.outputStatusBadge.className   = "badge badge-idle";
    DOM.outputStatusBadge.textContent = "Ready";
    showToast(`Loaded ${LANGUAGE_LABELS[lang] || lang} sample.`, "info");
}

// =============================================================================
// Toast Notifications
// =============================================================================
function showToast(message, type) {
    type = type || "info";
    const icons = { success: "\u2705", error: "\u274C", info: "\u2139\uFE0F", warning: "\u26A0\uFE0F" };
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${icons[type] || "\u2139\uFE0F"}</span><span>${message}</span>`;
    DOM.toastContainer.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity   = "0";
        toast.style.transform = "translateY(10px)";
        toast.style.transition = "all 0.3s ease";
        setTimeout(() => toast.remove(), 320);
    }, 4200);
}

// =============================================================================
// Event Listeners
// =============================================================================
function initEventListeners() {
    DOM.btnThemeToggle.addEventListener("click", () => {
        applyTheme(appState.theme === "dark" ? "light" : "dark");
    });

    DOM.selectLanguage.addEventListener("change", handleLanguageChange);

    DOM.sampleBtnGroup.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-sample]");
        if (btn) loadSample(btn.dataset.sample);
    });

    DOM.btnGenerate.addEventListener("click", handleGenerate);
    DOM.btnReplace.addEventListener("click",   handleReplace);
    DOM.btnClear.addEventListener("click",     handleClear);
    DOM.btnCopy.addEventListener("click",      handleCopy);
    DOM.btnDownload.addEventListener("click",  handleDownload);

    DOM.btnBannerRetry.addEventListener("click", () => {
        showToast("Checking Local AI status\u2026", "info");
        checkHealth();
    });
    DOM.btnBannerPull.addEventListener("click", () => {
        navigator.clipboard.writeText(`ollama pull ${CONFIG.DEFAULT_MODEL}`).catch(() => {});
        showToast(`Copied: ollama pull ${CONFIG.DEFAULT_MODEL}`, "success");
    });

    DOM.btnSetupModal.addEventListener("click", () => DOM.setupModal.classList.remove("hidden"));
    DOM.btnCloseModal.addEventListener("click", () => DOM.setupModal.classList.add("hidden"));
    DOM.btnModalDismiss.addEventListener("click", () => DOM.setupModal.classList.add("hidden"));
    DOM.setupModal.addEventListener("click", (e) => {
        if (e.target === DOM.setupModal) DOM.setupModal.classList.add("hidden");
    });

    DOM.btnModalTest.addEventListener("click", async () => {
        await checkHealth();
        if (appState.ollamaOnline && appState.modelInstalled) {
            showToast(`Ollama and ${CONFIG.DEFAULT_MODEL} are ready!`, "success");
            DOM.setupModal.classList.add("hidden");
        } else if (appState.ollamaOnline) {
            showToast(`Ollama is running but ${CONFIG.DEFAULT_MODEL} is not installed yet.`, "error");
        } else {
            showToast("Ollama is offline. Please start it first.", "error");
        }
    });

    document.querySelectorAll(".btn-copy-code").forEach((btn) => {
        btn.addEventListener("click", () => {
            const code = btn.getAttribute("data-code");
            if (code) {
                navigator.clipboard.writeText(code).catch(() => {});
                showToast(`Copied: ${code}`, "success");
            }
        });
    });

    // Ctrl+Enter shortcut to generate
    document.addEventListener("keydown", (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
            e.preventDefault();
            handleGenerate();
        }
    });
}
