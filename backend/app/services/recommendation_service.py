from typing import Any

PASSPHRASE_GUIDANCE: list[str] = [
    "Use several unrelated words rather than a single word or predictable pattern.",
    "Make the passphrase sufficiently long (aim for at least 16 characters).",
    "Avoid famous quotes, song lyrics, and familiar phrases.",
    "Avoid personal details such as names, birthdays, or addresses.",
    "Use a unique passphrase for every account.",
    "Store your passphrases in a reputable password manager.",
]

_PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


def generate_recommendations(
    analysis_result: dict[str, Any],
) -> list[dict[str, str]]:
    """Generate prioritized, deduplicated, non-sensitive security recommendations."""
    recommendations: list[dict[str, str]] = []
    seen_messages: set[str] = set()

    def _add(priority: str, category: str, message: str) -> None:
        if message not in seen_messages:
            seen_messages.add(message)
            recommendations.append(
                {
                    "priority": priority,
                    "category": category,
                    "message": message,
                }
            )

    length_info = analysis_result.get("length", {})
    if length_info.get("is_empty"):
        _add(
            "high",
            "length",
            "Enter a non-empty password or passphrase. Aim for at least 16 characters.",
        )
    elif length_info.get("is_short") or int(length_info.get("length", 0)) < 12:
        _add(
            "high",
            "length",
            "Use a longer password or passphrase. Aim for at least 16 characters.",
        )

    if analysis_result.get("common_password", {}).get("detected"):
        _add(
            "high",
            "common_password",
            "Replace common or predictable password patterns with a unique passphrase.",
        )

    if analysis_result.get("personal_info", {}).get("detected"):
        _add(
            "high",
            "personal_info",
            "Avoid using personal information that others may know or discover.",
        )

    if analysis_result.get("repetition", {}).get("detected"):
        _add(
            "medium",
            "repetition",
            "Avoid repeated characters or repeated sequences.",
        )

    if analysis_result.get("sequence", {}).get("detected"):
        _add(
            "medium",
            "sequence",
            "Avoid predictable sequences such as abc or 123.",
        )

    if analysis_result.get("keyboard_pattern", {}).get("detected"):
        _add(
            "medium",
            "keyboard_pattern",
            "Avoid predictable keyboard paths.",
        )

    if analysis_result.get("dictionary", {}).get("detected"):
        _add(
            "medium",
            "dictionary",
            "Avoid relying on a single common word. Use several unrelated words or a longer unpredictable construction.",
        )

    if analysis_result.get("zxcvbn", {}).get("detected"):
        _add(
            "medium",
            "zxcvbn",
            "Use a longer and less predictable password or passphrase.",
        )

    if not recommendations:
        _add(
            "low",
            "general",
            "No common weaknesses were detected. Keep this password unique to this account and store it in a reputable password manager.",
        )

    recommendations.sort(key=lambda item: _PRIORITY_ORDER.get(item["priority"], 99))
    return recommendations
