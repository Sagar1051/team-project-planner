"""Small helpers shared by all services."""
import json

from .errors import ValidationError


def parse(request, required=()):
    """Parse a JSON request string into a dict and check required keys."""
    try:
        data = json.loads(request) if isinstance(request, (str, bytes)) else request
    except (TypeError, ValueError):
        raise ValidationError("request is not valid JSON")
    if not isinstance(data, dict):
        raise ValidationError("request must be a JSON object")
    for key in required:
        if key not in data or data[key] is None:
            raise ValidationError(f"'{key}' is required")
    return data


def text(value, field, max_len, required=True):
    """Validate a string field: type, non-empty (if required), max length."""
    if not isinstance(value, str):
        raise ValidationError(f"'{field}' must be a string")
    value = value.strip()
    if required and not value:
        raise ValidationError(f"'{field}' must not be empty")
    if len(value) > max_len:
        raise ValidationError(f"'{field}' can be max {max_len} characters")
    return value
