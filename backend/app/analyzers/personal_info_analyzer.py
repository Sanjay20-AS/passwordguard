from typing import Any, Optional


def analyze_personal_info(
    password: str, personal_info: Optional[list[str]] = None
) -> dict[str, Any]:
    """Check if password overlaps with optional user-provided personal information."""
    if not personal_info:
        return {
            "category": "personal_info",
            "source": "custom",
            "enabled": False,
            "detected": False,
            "match_count": 0,
        }

    lowered_pw = password.lower()
    tokens = {
        item.strip().lower()
        for item in personal_info
        if isinstance(item, str) and len(item.strip()) >= 3
    }

    if not tokens:
        return {
            "category": "personal_info",
            "source": "custom",
            "enabled": False,
            "detected": False,
            "match_count": 0,
        }

    match_count = sum(1 for token in tokens if token in lowered_pw)

    return {
        "category": "personal_info",
        "source": "custom",
        "enabled": True,
        "detected": match_count > 0,
        "match_count": match_count,
    }
