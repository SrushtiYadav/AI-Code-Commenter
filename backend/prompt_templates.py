"""
Prompt construction and AI output cleaning for AI Code Commenter.
Supports all 17 programming languages with correct documentation conventions.
"""
import re


# ==============================================================================
# System Instructions (Core constraints passed to every prompt)
# ==============================================================================

SYSTEM_INSTRUCTIONS = """You are a professional software documentation engineer.

Your task is to document the provided source code.

Add accurate and useful comments, documentation, docstrings,
or language-specific documentation syntax.

Preserve the source code original behavior exactly.

Do not change program logic.
Do not rename variables, functions, classes, methods, or parameters.
Do not modify function signatures.
Do not add functionality.
Do not remove functionality.
Do not refactor.
Do not optimize.
Do not fix unrelated bugs.

Only improve documentation.

Use the correct documentation conventions for the requested programming language.

Return ONLY the final source code.

Do not use Markdown code fences.

Do not provide explanations.

Do not write conversational text."""


# ==============================================================================
# Language Display Names
# ==============================================================================

LANGUAGE_DISPLAY_NAMES = {
    "python":     "Python",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "java":       "Java",
    "c":          "C",
    "cpp":        "C++",
    "csharp":     "C#",
    "go":         "Go",
    "rust":       "Rust",
    "php":        "PHP",
    "ruby":       "Ruby",
    "kotlin":     "Kotlin",
    "swift":      "Swift",
    "sql":        "SQL",
    "html":       "HTML",
    "css":        "CSS",
    "shell":      "Shell / Bash",
}


# ==============================================================================
# Style Instructions per Language
# ==============================================================================

STYLE_INSTRUCTIONS = {
    "python": {
        "standard":    "Use standard PEP 257 Python docstring conventions and clear inline comments.",
        "google":      "Use Google Python Style Guide docstrings with standard sections (Args:, Returns:, Raises:, Yields:) where applicable.",
        "numpy":       "Use NumPy/SciPy documentation format with standard sections (Parameters, Returns, Raises, Notes) using underline dashes.",
        "detailed":    "Add comprehensive detailed comments and PEP 257 docstrings covering every parameter, return value, exception, and important logic step.",
        "educational": "Add detailed educational comments explaining what each block does, why, and how. Target beginner-to-intermediate developers.",
        "api":         "Focus on API-level documentation. Document all public interfaces, parameters, return types, and usage examples using PEP 257.",
    },
    "javascript": {
        "standard":    "Use standard JavaScript block comments (/* ... */) and line comments (//).",
        "jsdoc":       "Use JSDoc format (/** ... */) with accurate @param, @returns, @throws, and @type annotations where applicable.",
        "detailed":    "Add comprehensive JSDoc documentation and detailed inline comments explaining logic and edge cases.",
        "educational": "Add detailed educational comments explaining what each block does, why, and how, targeting beginner-to-intermediate developers.",
        "api":         "Use full JSDoc API documentation with @param, @returns, @throws, @example tags for all public functions.",
    },
    "typescript": {
        "standard":    "Use standard TypeScript comments. Leverage existing type annotations and add TSDoc block comments where helpful.",
        "tsdoc":       "Use TSDoc format (/** ... */) with @param, @returns, @remarks, @example, and @throws tags. Respect TypeScript type system.",
        "detailed":    "Add comprehensive TSDoc documentation with detailed inline comments, type explanations, and edge case notes.",
        "educational": "Add detailed educational comments explaining TypeScript types, interfaces, and logic targeting developers learning TypeScript.",
        "api":         "Full TSDoc API documentation with @param, @returns, @throws, @example, and @public/@internal annotations.",
    },
    "java": {
        "standard":    "Use standard Java block comments and single-line comments following Java conventions.",
        "javadoc":     "Use Javadoc format (/** ... */) with @param, @return, @throws, @author, and @see tags for all public methods and classes.",
        "detailed":    "Add comprehensive Javadoc and detailed inline comments for all methods, classes, fields, and important logic.",
        "educational": "Add detailed educational comments explaining Java idioms, OOP patterns, and logic targeting developers learning Java.",
        "api":         "Full Javadoc API documentation with @param, @return, @throws, @since, and @see tags for all public APIs.",
    },
    "c": {
        "standard":    "Use standard C block comments (/* ... */) and line comments (//) for functions and important logic.",
        "doxygen":     "Use Doxygen format (/** ... */ or /*! ... */) with @brief, @param, @return, @note, and @warning tags.",
        "detailed":    "Add comprehensive Doxygen documentation and detailed inline comments explaining pointers, memory, and algorithmic steps.",
        "educational": "Add detailed educational comments explaining C idioms, memory management, and low-level concepts.",
        "api":         "Full Doxygen API documentation with @brief, @param, @return, @pre, @post, and @note tags.",
    },
    "cpp": {
        "standard":    "Use standard C++ block comments (/* ... */) and line comments (//) following modern C++ conventions.",
        "doxygen":     "Use Doxygen format (/** ... */) with @brief, @param, @return, @tparam (for templates), @throws, and @note tags.",
        "detailed":    "Add comprehensive Doxygen documentation and detailed inline comments explaining templates, RAII, and C++ idioms.",
        "educational": "Add detailed educational comments explaining C++ features, templates, OOP, and memory management.",
        "api":         "Full Doxygen API documentation with @brief, @param, @tparam, @return, @throws, and @since tags.",
    },
    "csharp": {
        "standard":    "Use standard C# block comments (/* ... */) and single-line comments (//).",
        "xmldoc":      "Use C# XML Documentation Comments (/// <summary>, <param>, <returns>, <exception>, <remarks>, <example>) for all public members.",
        "detailed":    "Add comprehensive XML Documentation Comments and detailed inline comments for all members, properties, and important logic.",
        "educational": "Add detailed educational comments explaining C# features, LINQ, async/await, and .NET patterns.",
        "api":         "Full XML Documentation Comments with <summary>, <param>, <returns>, <exception>, <example>, and <remarks> for all public APIs.",
    },
    "go": {
        "standard":    "Use GoDoc conventions: single-line comments starting with the function/type name, and package-level doc comments.",
        "godoc":       "Use GoDoc format strictly: comments immediately preceding declarations, starting with the identifier name. Include package documentation.",
        "detailed":    "Add comprehensive GoDoc comments for all exported and unexported identifiers, plus detailed inline comments for complex logic.",
        "educational": "Add detailed educational comments explaining Go idioms, goroutines, channels, interfaces, and error handling.",
        "api":         "Full GoDoc API documentation for all exported symbols with complete descriptions, parameters, return values, and error conditions.",
    },
    "rust": {
        "standard":    "Use standard Rust comments (// single-line, /* block */) for functions and important logic.",
        "rustdoc":     "Use Rustdoc comments (/// outer doc, //! inner module doc) with # Examples, # Errors, # Panics, and # Safety sections where appropriate.",
        "detailed":    "Add comprehensive Rustdoc documentation with detailed inline comments explaining ownership, borrowing, lifetimes, and logic.",
        "educational": "Add detailed educational comments explaining Rust ownership, borrowing, lifetimes, traits, and error handling.",
        "api":         "Full Rustdoc API documentation with /// comments, # Examples, # Errors, # Panics, and # Safety sections for all public items.",
    },
    "php": {
        "standard":    "Use standard PHP block comments (/* ... */) and line comments (//) following PHP conventions.",
        "phpdoc":      "Use PHPDoc format (/** ... */) with @param, @return, @throws, @var, @property, and @author tags.",
        "detailed":    "Add comprehensive PHPDoc documentation and detailed inline comments for all functions, classes, and important logic.",
        "educational": "Add detailed educational comments explaining PHP idioms, OOP, and web development patterns.",
        "api":         "Full PHPDoc API documentation with @param, @return, @throws, @api, and @since tags for all public functions.",
    },
    "ruby": {
        "standard":    "Use standard Ruby comments (#) following Ruby documentation conventions.",
        "yard":        "Use YARD documentation format with @param, @return, @raise, @yield, @yieldparam, and @example tags.",
        "detailed":    "Add comprehensive YARD documentation and detailed inline comments explaining Ruby idioms, blocks, and metaprogramming.",
        "educational": "Add detailed educational comments explaining Ruby syntax, blocks, procs, lambdas, and OOP.",
        "api":         "Full YARD API documentation with @param, @return, @raise, @example, and @since tags for all public methods.",
    },
    "kotlin": {
        "standard":    "Use standard Kotlin block comments (/* ... */) and single-line comments (//) following Kotlin conventions.",
        "kdoc":        "Use KDoc format (/** ... */) with @param, @return, @throws, @constructor, @property, and @sample tags.",
        "detailed":    "Add comprehensive KDoc documentation and detailed inline comments for all functions, classes, and important Kotlin features.",
        "educational": "Add detailed educational comments explaining Kotlin features, coroutines, extension functions, and null safety.",
        "api":         "Full KDoc API documentation with @param, @return, @throws, @since, and @sample for all public APIs.",
    },
    "swift": {
        "standard":    "Use standard Swift comments (// and /* ... */) following Swift documentation conventions.",
        "swiftdoc":    "Use Swift documentation comments (/// or /** ... */) with - Parameter, - Returns, - Throws, - Note, - Important, and - Example markup.",
        "detailed":    "Add comprehensive Swift documentation comments and detailed inline comments for all functions, classes, protocols, and important logic.",
        "educational": "Add detailed educational comments explaining Swift features, optionals, closures, protocols, and memory management.",
        "api":         "Full Swift documentation comments with - Parameter, - Returns, - Throws, - Precondition, - Postcondition for all public APIs.",
    },
    "sql": {
        "standard":    "Use standard SQL line comments (--) and block comments (/* ... */) to document queries, tables, procedures, and important logic.",
        "detailed":    "Add detailed SQL comments explaining the purpose of each query block, JOINs, WHERE conditions, and optimization notes.",
        "educational": "Add educational SQL comments explaining what each clause does, how JOINs work, and performance considerations.",
    },
    "html": {
        "standard":    "Use standard HTML comments (<!-- ... -->) to document sections, components, and non-obvious markup decisions.",
        "detailed":    "Add detailed HTML comments documenting the purpose of major sections, component structure, and accessibility notes.",
        "educational": "Add educational HTML comments explaining the purpose of elements, attributes, and document structure.",
    },
    "css": {
        "standard":    "Use standard CSS block comments (/* ... */) to document selectors, rules, and important layout decisions.",
        "detailed":    "Add detailed CSS comments explaining the purpose of selectors, cascade/specificity decisions, and responsive design rules.",
        "educational": "Add educational CSS comments explaining how each rule works, the cascade, specificity, and layout concepts.",
    },
    "shell": {
        "standard":    "Use standard shell comments (#) to document the script purpose, functions, and important command sequences.",
        "detailed":    "Add detailed shell comments explaining each command, flags used, pipelines, and error handling patterns.",
        "educational": "Add educational shell comments explaining command syntax, flags, pipelines, and scripting best practices.",
    },
}


# ==============================================================================
# Detail Level Instructions
# ==============================================================================

DETAIL_INSTRUCTIONS = {
    "minimal": (
        "Detail Level: MINIMAL. "
        "Add only essential top-level docstrings for major public functions, classes, and modules. "
        "Keep all comments sparse, concise, and only where truly necessary."
    ),
    "standard": (
        "Detail Level: STANDARD. "
        "Add professional docstrings to all functions, methods, and classes. "
        "Include helpful inline comments for non-obvious or complex logic. "
        "Strike a balance between completeness and readability."
    ),
    "detailed": (
        "Detail Level: DETAILED. "
        "Add comprehensive documentation for every function, method, class, and module. "
        "Document every parameter with its type and purpose. "
        "Document every return value and possible exceptions or errors. "
        "Add step-by-step inline comments for key algorithmic or business logic. "
        "Note edge cases and important assumptions where appropriate."
    ),
}


# ==============================================================================
# Prompt Builder
# ==============================================================================

def build_prompt(code: str, language: str, style: str, detail: str) -> str:
    """
    Constructs the complete prompt string to send to Ollama.

    Args:
        code: Raw source code to be documented.
        language: Language identifier (e.g. 'python', 'javascript').
        style: Documentation style identifier (e.g. 'google', 'jsdoc').
        detail: Detail level identifier ('minimal', 'standard', 'detailed').

    Returns:
        A fully composed prompt string for the AI model.
    """
    lang_key = language.lower().strip()
    style_key = style.lower().strip()
    detail_key = detail.lower().strip()

    lang_name = LANGUAGE_DISPLAY_NAMES.get(lang_key, lang_key.capitalize())

    style_desc = STYLE_INSTRUCTIONS.get(lang_key, {}).get(
        style_key,
        f"Use professional standard {lang_name} documentation and comments."
    )

    detail_desc = DETAIL_INSTRUCTIONS.get(
        detail_key,
        DETAIL_INSTRUCTIONS["standard"]
    )

    prompt = f"""{SYSTEM_INSTRUCTIONS}

Target Programming Language: {lang_name}
Documentation Style: {style_desc}
Documentation Detail: {detail_desc}

Source Code to Document:
{code}

Documented Source Code (RAW CODE ONLY, NO CODE FENCES, NO CONVERSATION):"""

    return prompt


# ==============================================================================
# Output Cleaner
# ==============================================================================

# All language identifiers Ollama might use in a fenced code block
_FENCE_LANGS = (
    "python", "py",
    "javascript", "js",
    "typescript", "ts",
    "java",
    "c", "cpp", "c++", "cxx",
    "csharp", "cs", "c#",
    "go", "golang",
    "rust", "rs",
    "php",
    "ruby", "rb",
    "kotlin", "kt",
    "swift",
    "sql",
    "html",
    "css",
    "shell", "bash", "sh", "zsh", "fish",
)

_FENCE_LANG_PATTERN = "|".join(re.escape(l) for l in _FENCE_LANGS)

_FULL_FENCE_RE = re.compile(
    r'^\s*```(?:' + _FENCE_LANG_PATTERN + r')?\s*\n(.*?)\n?\s*```\s*$',
    re.DOTALL | re.IGNORECASE,
)

_OPEN_FENCE_RE = re.compile(
    r'^\s*```(?:' + _FENCE_LANG_PATTERN + r')?\s*\n',
    re.IGNORECASE,
)

_CLOSE_FENCE_RE = re.compile(r'\n\s*```\s*$')

_CONVERSATIONAL_PREFIXES = [
    re.compile(r'^(?:here\s+is\s+(?:the|your)\s+(?:commented|documented|updated)?\s*(?:source\s+)?code:?\s*\n+)', re.IGNORECASE),
    re.compile(r'^(?:certainly[!,.]?\s+(?:here\s+is\s+(?:the|your)\s+(?:documented)?\s*code:?\s*\n+))', re.IGNORECASE),
    re.compile(r'^(?:below\s+is\s+the\s+(?:commented|documented|updated)?\s*(?:source\s+)?code:?\s*\n+)', re.IGNORECASE),
    re.compile(r'^(?:sure[!,.]?\s+(?:here\s+is\s+(?:the|your)?\s*(?:documented)?\s*code:?\s*\n+))', re.IGNORECASE),
    re.compile(r'^(?:of\s+course[!,.]?\s+)', re.IGNORECASE),
    re.compile(r'^(?:i\s+have\s+(?:added|included|updated)\s+.*?:\s*\n+)', re.IGNORECASE),
]

_CONVERSATIONAL_SUFFIXES = [
    re.compile(r'\n+(?:i\s+hope\s+this\s+helps.*)$', re.IGNORECASE),
    re.compile(r'\n+(?:let\s+me\s+know\s+if\s+you\s+need.*)$', re.IGNORECASE),
    re.compile(r'\n+(?:feel\s+free\s+to\s+ask.*)$', re.IGNORECASE),
    re.compile(r'\n+(?:please\s+(?:note|let\s+me\s+know).*)$', re.IGNORECASE),
    re.compile(r'\n+(?:note:\s+i\s+have.*)$', re.IGNORECASE),
]


def clean_ai_output(raw_output: str) -> str:
    """
    Strips markdown code fences, conversational phrases, and trailing noise
    from the model output, returning only clean source code.

    Args:
        raw_output: The raw string response from the Ollama model.

    Returns:
        Cleaned source code string with a single trailing newline.
    """
    if not raw_output:
        return ""

    text = raw_output.strip()

    # Try to extract content from a fully-fenced block
    match = _FULL_FENCE_RE.match(text)
    if match:
        text = match.group(1)
    else:
        # Remove orphan opening fence
        text = _OPEN_FENCE_RE.sub('', text)
        # Remove orphan closing fence
        text = _CLOSE_FENCE_RE.sub('', text)

    # Strip conversational prefixes
    for pattern in _CONVERSATIONAL_PREFIXES:
        text = pattern.sub('', text)

    # Strip conversational suffixes
    for pattern in _CONVERSATIONAL_SUFFIXES:
        text = pattern.sub('', text)

    return text.rstrip() + "\n"
