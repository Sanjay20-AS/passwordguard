from typing import Any


def analyze_characters(password: str) -> dict[str, Any]:
    """Analyze character-class diversity and unique-character count."""
    has_uppercase = any(ch.isupper() for ch in password)
    has_lowercase = any(ch.islower() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_symbol = any(not ch.isalnum() and not ch.isspace() for ch in password)
    has_whitespace = any(ch.isspace() for ch in password)

    diversity_count = sum(
        [has_uppercase, has_lowercase, has_digit, has_symbol]
    )
    unique_count = len(set(password))
    low_diversity = len(password) > 0 and diversity_count < 3

    return {
        "category": "character_diversity",
        "source": "custom",
        "detected": low_diversity,
        "has_uppercase": has_uppercase,
        "has_lowercase": has_lowercase,
        "has_digit": has_digit,
        "has_symbol": has_symbol,
        "has_whitespace": has_whitespace,
        "diversity_count": diversity_count,
        "unique_count": unique_count,
    }
