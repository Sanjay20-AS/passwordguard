from typing import Any


def analyze_length(password: str) -> dict[str, Any]:
    """Analyze password length using Unicode code-point count without modification."""
    length = len(password)
    is_empty = length == 0
    is_short = 0 < length < 8

    return {
        "category": "length",
        "source": "custom",
        "detected": is_empty or is_short,
        "length": length,
        "is_empty": is_empty,
        "is_short": is_short,
    }
