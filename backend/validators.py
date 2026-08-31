"""
Input validation utilities for the AI Code Commenter API.
Separates validation logic from the Flask route handlers for testability.
"""
from backend.config import (
    SUPPORTED_LANGUAGES,
    SUPPORTED_STYLES,
    SUPPORTED_DETAILS,
    MAX_CODE_SIZE_BYTES,
)


class ValidationError(Exception):
    """Raised when request input fails validation. Carries a human-readable message."""

    def __init__(self, message: str, field: str = ""):
        super().__init__(message)
        self.message = message
        self.field = field


def validate_code(code) -> str:
    """
    Validates the submitted source code value.

    Args:
        code: The raw value from the request payload.

    Returns:
        The validated code string (unchanged).

    Raises:
        ValidationError: If the value is missing, empty, not a string, or too large.
    """
    if code is None:
        raise ValidationError("The 'code' field is required.", field="code")

    if not isinstance(code, str):
        raise ValidationError("The 'code' field must be a string.", field="code")

    if not code.strip():
        raise ValidationError("The 'code' field cannot be empty or whitespace only.", field="code")

    size_bytes = len(code.encode("utf-8"))
    if size_bytes > MAX_CODE_SIZE_BYTES:
        limit_kb = MAX_CODE_SIZE_BYTES // 1024
        actual_kb = size_bytes / 1024
        raise ValidationError(
            f"Submitted code is {actual_kb:.1f} KB, which exceeds the maximum allowed size of {limit_kb} KB.",
            field="code",
        )

    return code


def validate_language(language) -> str:
    """
    Validates the 'language' field from the request.

    Args:
        language: The raw value from the request payload.

    Returns:
        Normalized lowercase language identifier string.

    Raises:
        ValidationError: If missing, not a string, or unsupported.
    """
    if language is None:
        raise ValidationError("The 'language' field is required.", field="language")

    if not isinstance(language, str):
        raise ValidationError("The 'language' field must be a string.", field="language")

    normalized = language.lower().strip()

    if not normalized:
        raise ValidationError("The 'language' field cannot be empty.", field="language")

    if normalized not in SUPPORTED_LANGUAGES:
        supported = ", ".join(SUPPORTED_LANGUAGES)
        raise ValidationError(
            f"Unsupported language '{language}'. Supported languages: {supported}.",
            field="language",
        )

    return normalized


def validate_style(style, language: str) -> str:
    """
    Validates the documentation 'style' field for a given language.

    Args:
        style: The raw value from the request payload.
        language: Already-validated normalized language identifier.

    Returns:
        Normalized lowercase style identifier string.

    Raises:
        ValidationError: If missing, not a string, or not supported for the language.
    """
    if style is None:
        raise ValidationError("The 'style' field is required.", field="style")

    if not isinstance(style, str):
        raise ValidationError("The 'style' field must be a string.", field="style")

    normalized = style.lower().strip()

    if not normalized:
        raise ValidationError("The 'style' field cannot be empty.", field="style")

    allowed = SUPPORTED_STYLES.get(language, [])
    if normalized not in allowed:
        raise ValidationError(
            f"Invalid style '{style}' for language '{language}'. "
            f"Allowed styles: {', '.join(allowed)}.",
            field="style",
        )

    return normalized


def validate_detail(detail) -> str:
    """
    Validates the 'detail' level field from the request.

    Args:
        detail: The raw value from the request payload.

    Returns:
        Normalized lowercase detail level string.

    Raises:
        ValidationError: If missing, not a string, or unsupported.
    """
    if detail is None:
        raise ValidationError("The 'detail' field is required.", field="detail")

    if not isinstance(detail, str):
        raise ValidationError("The 'detail' field must be a string.", field="detail")

    normalized = detail.lower().strip()

    if not normalized:
        raise ValidationError("The 'detail' field cannot be empty.", field="detail")

    if normalized not in SUPPORTED_DETAILS:
        raise ValidationError(
            f"Invalid detail level '{detail}'. Allowed levels: {', '.join(SUPPORTED_DETAILS)}.",
            field="detail",
        )

    return normalized


def validate_generate_request(data: dict) -> dict:
    """
    Validates the full POST /api/generate request payload.

    Args:
        data: Parsed JSON dictionary from the Flask request.

    Returns:
        Dictionary with validated and normalized fields:
        {'code': str, 'language': str, 'style': str, 'detail': str}

    Raises:
        ValidationError: On the first validation failure encountered.
    """
    code = validate_code(data.get("code"))
    language = validate_language(data.get("language"))
    style = validate_style(data.get("style"), language)
    detail = validate_detail(data.get("detail"))

    return {
        "code": code,
        "language": language,
        "style": style,
        "detail": detail,
    }
