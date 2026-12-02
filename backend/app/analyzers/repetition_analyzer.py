from typing import Any


def analyze_repetition(password: str) -> dict[str, Any]:
    """Detect repeated characters (3+) and repeated multi-character sequences."""
    repeated_char_runs = 0
    repeated_sequence_runs = 0

    n = len(password)
    i = 0
    while i < n:
        j = i + 1
        while j < n and password[j] == password[i]:
            j += 1
        if j - i >= 3:
            repeated_char_runs += 1
        i = j

    # Detect consecutive repeated substrings of length >= 2 (e.g., abcabc, 121212)
    covered_indices: set[int] = set()
    for seq_len in range(2, (n // 2) + 1):
        idx = 0
        while idx <= n - 2 * seq_len:
            if idx in covered_indices:
                idx += 1
                continue
            chunk = password[idx : idx + seq_len]
            # Skip if chunk is all the same character (already counted as char run)
            if len(set(chunk)) == 1:
                idx += 1
                continue
            repeats = 1
            pos = idx + seq_len
            while pos + seq_len <= n and password[pos : pos + seq_len] == chunk:
                repeats += 1
                pos += seq_len
            if repeats >= 2:
                repeated_sequence_runs += 1
                covered_indices.update(range(idx, pos))
                idx = pos
            else:
                idx += 1

    detected = repeated_char_runs > 0 or repeated_sequence_runs > 0
    return {
        "category": "repetition",
        "source": "custom",
        "detected": detected,
        "repeated_char_runs": repeated_char_runs,
        "repeated_sequence_runs": repeated_sequence_runs,
    }
