"""
Tests for backend/prompt_templates.py.
Verifies prompt construction and output cleaning logic.
"""
import pytest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.prompt_templates import build_prompt, clean_ai_output, SYSTEM_INSTRUCTIONS


# ==============================================================================
# build_prompt
# ==============================================================================

class TestBuildPrompt:
    def _prompt(self, lang="python", style="standard", detail="standard", code="def foo(): pass"):
        return build_prompt(code, lang, style, detail)

    def test_prompt_contains_system_instructions(self):
        prompt = self._prompt()
        # Key constraint from SYSTEM_INSTRUCTIONS
        assert "Do not change program logic" in prompt

    def test_prompt_contains_code(self):
        code = "def my_function(): return 42"
        prompt = build_prompt(code, "python", "standard", "standard")
        assert code in prompt

    def test_prompt_contains_language_name(self):
        prompt = self._prompt(lang="python")
        assert "Python" in prompt

    def test_prompt_javascript_display_name(self):
        prompt = self._prompt(lang="javascript", style="jsdoc")
        assert "JavaScript" in prompt

    def test_prompt_typescript_display_name(self):
        prompt = self._prompt(lang="typescript", style="tsdoc")
        assert "TypeScript" in prompt

    def test_prompt_java_display_name(self):
        prompt = self._prompt(lang="java", style="javadoc")
        assert "Java" in prompt

    def test_prompt_go_display_name(self):
        prompt = self._prompt(lang="go", style="godoc")
        assert "Go" in prompt

    def test_prompt_rust_display_name(self):
        prompt = self._prompt(lang="rust", style="rustdoc")
        assert "Rust" in prompt

    def test_prompt_csharp_display_name(self):
        prompt = self._prompt(lang="csharp", style="xmldoc")
        assert "C#" in prompt

    def test_prompt_cpp_display_name(self):
        prompt = self._prompt(lang="cpp", style="doxygen")
        assert "C++" in prompt

    def test_prompt_shell_display_name(self):
        prompt = self._prompt(lang="shell", style="standard")
        assert "Shell" in prompt or "Bash" in prompt

    def test_prompt_contains_style_instruction(self):
        prompt = self._prompt(lang="python", style="google")
        assert "Google" in prompt

    def test_prompt_contains_numpy_style(self):
        prompt = self._prompt(lang="python", style="numpy")
        assert "NumPy" in prompt or "numpy" in prompt.lower()

    def test_prompt_contains_detail_level(self):
        prompt = self._prompt(detail="minimal")
        assert "MINIMAL" in prompt

    def test_prompt_detailed_level(self):
        prompt = self._prompt(detail="detailed")
        assert "DETAILED" in prompt

    def test_prompt_ends_with_marker(self):
        prompt = self._prompt()
        assert "RAW CODE ONLY" in prompt or "NO CODE FENCES" in prompt

    def test_prompt_case_insensitive_inputs(self):
        prompt = build_prompt("x=1", "PYTHON", "GOOGLE", "DETAILED")
        assert "Python" in prompt

    def test_all_17_languages_build_without_error(self):
        languages = [
            ("python", "standard"), ("javascript", "jsdoc"), ("typescript", "tsdoc"),
            ("java", "javadoc"), ("c", "doxygen"), ("cpp", "doxygen"),
            ("csharp", "xmldoc"), ("go", "godoc"), ("rust", "rustdoc"),
            ("php", "phpdoc"), ("ruby", "yard"), ("kotlin", "kdoc"),
            ("swift", "swiftdoc"), ("sql", "standard"), ("html", "standard"),
            ("css", "standard"), ("shell", "standard"),
        ]
        for lang, style in languages:
            prompt = build_prompt("x = 1", lang, style, "standard")
            assert isinstance(prompt, str) and len(prompt) > 100, f"Prompt too short for {lang}"


# ==============================================================================
# clean_ai_output
# ==============================================================================

class TestCleanAiOutput:
    def test_empty_string_returns_empty(self):
        assert clean_ai_output("") == ""

    def test_none_returns_empty(self):
        assert clean_ai_output(None) == ""

    def test_plain_code_returned_with_trailing_newline(self):
        code = "def foo():\n    return 42"
        result = clean_ai_output(code)
        assert "def foo():" in result
        assert result.endswith("\n")

    def test_strips_python_fence(self):
        raw = "```python\ndef foo():\n    pass\n```"
        result = clean_ai_output(raw)
        assert "```" not in result
        assert "def foo():" in result

    def test_strips_javascript_fence(self):
        raw = "```javascript\nfunction foo() {}\n```"
        result = clean_ai_output(raw)
        assert "```" not in result
        assert "function foo()" in result

    def test_strips_generic_fence(self):
        raw = "```\ndef bar(): pass\n```"
        result = clean_ai_output(raw)
        assert "```" not in result
        assert "def bar()" in result

    def test_strips_here_is_prefix(self):
        raw = "Here is the documented code:\ndef foo(): pass"
        result = clean_ai_output(raw)
        assert "Here is" not in result

    def test_strips_certainly_prefix(self):
        raw = "Certainly! Here is the documented code:\ndef foo(): pass"
        result = clean_ai_output(raw)
        assert "Certainly" not in result

    def test_strips_below_is_prefix(self):
        raw = "Below is the documented code:\ndef foo(): pass"
        result = clean_ai_output(raw)
        assert "Below is" not in result

    def test_strips_i_hope_suffix(self):
        raw = "def foo(): pass\n\nI hope this helps!"
        result = clean_ai_output(raw)
        assert "I hope" not in result

    def test_strips_let_me_know_suffix(self):
        raw = "def foo(): pass\n\nLet me know if you need anything else."
        result = clean_ai_output(raw)
        assert "Let me know" not in result

    def test_result_always_ends_with_newline(self):
        result = clean_ai_output("x = 1")
        assert result.endswith("\n")

    def test_strips_rust_fence(self):
        raw = "```rust\nfn main() {}\n```"
        result = clean_ai_output(raw)
        assert "```" not in result
        assert "fn main()" in result

    def test_strips_shell_fence(self):
        raw = "```bash\necho hello\n```"
        result = clean_ai_output(raw)
        assert "```" not in result
        assert "echo hello" in result

    def test_code_with_existing_comments_preserved(self):
        code = "# existing comment\ndef foo():\n    # inline\n    return 1"
        result = clean_ai_output(code)
        assert "# existing comment" in result
        assert "# inline" in result
