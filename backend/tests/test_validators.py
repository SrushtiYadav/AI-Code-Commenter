"""
Tests for backend/validators.py.
Exercises every validation function in isolation.
"""
import pytest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.validators import (
    ValidationError,
    validate_code,
    validate_language,
    validate_style,
    validate_detail,
    validate_generate_request,
)
from backend.config import MAX_CODE_SIZE_BYTES


# ==============================================================================
# validate_code
# ==============================================================================

class TestValidateCode:
    def test_valid_code_returned_unchanged(self):
        code = "def foo(): pass"
        assert validate_code(code) == code

    def test_none_raises(self):
        with pytest.raises(ValidationError) as exc:
            validate_code(None)
        assert "required" in exc.value.message.lower()

    def test_non_string_raises(self):
        with pytest.raises(ValidationError):
            validate_code(12345)

    def test_empty_string_raises(self):
        with pytest.raises(ValidationError):
            validate_code("")

    def test_whitespace_only_raises(self):
        with pytest.raises(ValidationError):
            validate_code("   \n\t  ")

    def test_code_at_limit_passes(self):
        code = "x" * (MAX_CODE_SIZE_BYTES - 10)
        result = validate_code(code)
        assert result == code

    def test_code_over_limit_raises(self):
        code = "x" * (MAX_CODE_SIZE_BYTES + 1)
        with pytest.raises(ValidationError) as exc:
            validate_code(code)
        assert "KB" in exc.value.message or "64" in exc.value.message

    def test_multiline_code_passes(self):
        code = "def foo():\n    return 42\n"
        assert validate_code(code) == code


# ==============================================================================
# validate_language
# ==============================================================================

class TestValidateLanguage:
    def test_valid_languages_pass(self):
        for lang in ["python", "javascript", "typescript", "java", "c", "cpp",
                     "csharp", "go", "rust", "php", "ruby", "kotlin", "swift",
                     "sql", "html", "css", "shell"]:
            result = validate_language(lang)
            assert result == lang

    def test_language_normalized_lowercase(self):
        assert validate_language("Python") == "python"
        assert validate_language("JAVASCRIPT") == "javascript"

    def test_unsupported_language_raises(self):
        with pytest.raises(ValidationError):
            validate_language("brainfuck")

    def test_none_raises(self):
        with pytest.raises(ValidationError):
            validate_language(None)

    def test_empty_raises(self):
        with pytest.raises(ValidationError):
            validate_language("")

    def test_non_string_raises(self):
        with pytest.raises(ValidationError):
            validate_language(42)


# ==============================================================================
# validate_style
# ==============================================================================

class TestValidateStyle:
    def test_valid_style_for_python(self):
        assert validate_style("google", "python") == "google"
        assert validate_style("numpy", "python") == "numpy"
        assert validate_style("standard", "python") == "standard"

    def test_valid_style_for_javascript(self):
        assert validate_style("jsdoc", "javascript") == "jsdoc"

    def test_tsdoc_for_typescript(self):
        assert validate_style("tsdoc", "typescript") == "tsdoc"

    def test_javadoc_for_java(self):
        assert validate_style("javadoc", "java") == "javadoc"

    def test_doxygen_for_c(self):
        assert validate_style("doxygen", "c") == "doxygen"

    def test_doxygen_for_cpp(self):
        assert validate_style("doxygen", "cpp") == "doxygen"

    def test_xmldoc_for_csharp(self):
        assert validate_style("xmldoc", "csharp") == "xmldoc"

    def test_godoc_for_go(self):
        assert validate_style("godoc", "go") == "godoc"

    def test_rustdoc_for_rust(self):
        assert validate_style("rustdoc", "rust") == "rustdoc"

    def test_phpdoc_for_php(self):
        assert validate_style("phpdoc", "php") == "phpdoc"

    def test_yard_for_ruby(self):
        assert validate_style("yard", "ruby") == "yard"

    def test_kdoc_for_kotlin(self):
        assert validate_style("kdoc", "kotlin") == "kdoc"

    def test_swiftdoc_for_swift(self):
        assert validate_style("swiftdoc", "swift") == "swiftdoc"

    def test_invalid_style_for_language_raises(self):
        with pytest.raises(ValidationError):
            validate_style("jsdoc", "python")   # jsdoc is JS-only

    def test_none_raises(self):
        with pytest.raises(ValidationError):
            validate_style(None, "python")

    def test_non_string_raises(self):
        with pytest.raises(ValidationError):
            validate_style(99, "python")

    def test_style_normalized_lowercase(self):
        assert validate_style("GOOGLE", "python") == "google"


# ==============================================================================
# validate_detail
# ==============================================================================

class TestValidateDetail:
    def test_valid_detail_levels(self):
        for level in ["minimal", "standard", "detailed"]:
            assert validate_detail(level) == level

    def test_detail_normalized_lowercase(self):
        assert validate_detail("MINIMAL") == "minimal"
        assert validate_detail("Standard") == "standard"

    def test_invalid_detail_raises(self):
        with pytest.raises(ValidationError):
            validate_detail("extreme")

    def test_none_raises(self):
        with pytest.raises(ValidationError):
            validate_detail(None)

    def test_empty_raises(self):
        with pytest.raises(ValidationError):
            validate_detail("")


# ==============================================================================
# validate_generate_request
# ==============================================================================

class TestValidateGenerateRequest:
    def test_valid_full_request(self):
        data = {
            "code": "def foo(): pass",
            "language": "python",
            "style": "google",
            "detail": "standard",
        }
        result = validate_generate_request(data)
        assert result["code"] == data["code"]
        assert result["language"] == "python"
        assert result["style"] == "google"
        assert result["detail"] == "standard"

    def test_missing_code_raises(self):
        with pytest.raises(ValidationError):
            validate_generate_request({"language": "python", "style": "standard", "detail": "standard"})

    def test_missing_language_raises(self):
        with pytest.raises(ValidationError):
            validate_generate_request({"code": "x=1", "style": "standard", "detail": "standard"})

    def test_missing_style_raises(self):
        with pytest.raises(ValidationError):
            validate_generate_request({"code": "x=1", "language": "python", "detail": "standard"})

    def test_missing_detail_raises(self):
        with pytest.raises(ValidationError):
            validate_generate_request({"code": "x=1", "language": "python", "style": "standard"})
