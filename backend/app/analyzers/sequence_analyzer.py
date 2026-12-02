from typing import Any


def _count_sequences(password: str, min_len: int = 3) -> tuple[int, int]:
    """Count ascending/descending alphabetic and numeric sequences of length >= min_len."""
    alpha_count = 0
    digit_count = 0
    n = len(password)
    i = 0

    while i < n:
        ch = password[i]
        if ch.isascii() and (ch.isalpha() or ch.isdigit()):
            is_alpha = ch.isalpha()
            direction = 0
            j = i + 1
            while j < n:
                prev = password[j - 1]
                curr = password[j]
                if is_alpha and curr.isascii() and curr.isalpha():
                    diff = ord(curr.lower()) - ord(prev.lower())
                elif not is_alpha and curr.isascii() and curr.isdigit():
                    diff = ord(curr) - ord(prev)
                else:
                    break

                if diff in (1, -1) and (direction == 0 or diff == direction):
                    direction = diff
                    j += 1
                else:
                    break

            if j - i >= min_len:
                if is_alpha:
                    alpha_count += 1
                else:
                    digit_count += 1
                i = j
                continue
        i += 1

    return alpha_count, digit_count


def analyze_sequences(password: str) -> dict[str, Any]:
    """Identify predictable ascending or descending alphabetic and numeric sequences."""
    alpha_sequences, digit_sequences = _count_sequences(password, min_len=3)
    detected = (alpha_sequences + digit_sequences) > 0

    return {
        "category": "sequence",
        "source": "custom",
        "detected": detected,
        "alphabetic_sequences": alpha_sequences,
        "numeric_sequences": digit_sequences,
    }
