from typing import Any

_KEYBOARD_ROWS = (
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
    "1qaz",
    "2wsx",
    "3edc",
    "4rfv",
    "5tgb",
    "6yhn",
    "7ujm",
    "qazwsx",
    "zaq12wsx",
)


def _build_patterns(min_len: int = 4) -> set[str]:
    patterns: set[str] = set()
    for row in _KEYBOARD_ROWS:
        for seq in (row, row[::-1]):
            for start in range(len(seq) - min_len + 1):
                for end in range(start + min_len, len(seq) + 1):
                    patterns.add(seq[start:end])
    return patterns


_PATTERNS = _build_patterns(min_len=4)


def analyze_keyboard_patterns(password: str) -> dict[str, Any]:
    """Detect common deterministic QWERTY keyboard patterns."""
    lowered = password.lower()
    pattern_count = sum(1 for pat in _PATTERNS if pat in lowered)

    return {
        "category": "keyboard_pattern",
        "source": "custom",
        "detected": pattern_count > 0,
        "pattern_matches": pattern_count,
    }
