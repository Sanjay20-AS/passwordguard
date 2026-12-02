import re
from pathlib import Path
from typing import Any, Optional

_DEFAULT_DATASET = (
    Path(__file__).resolve().parents[3] / "data" / "dictionary_words.txt"
)


def _load_dictionary(path: Path) -> tuple[bool, set[str]]:
    if not path.is_file():
        return False, set()
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return False, set()
    words = {
        line.strip().lower()
        for line in lines
        if line.strip() and not line.lstrip().startswith("#")
    }
    return True, words


def analyze_dictionary(
    password: str, dataset_path: Optional[Path] = None
) -> dict[str, Any]:
    """Identify recognizable dictionary words in alphabetic segments."""
    path = Path(dataset_path) if dataset_path is not None else _DEFAULT_DATASET
    available, dictionary = _load_dictionary(path)

    if not available or not password:
        return {
            "category": "dictionary",
            "source": "custom",
            "detected": False,
            "dataset_available": available,
            "word_matches": 0,
        }

    # Split alphabetic segments and CamelCase words (length >= 4) to avoid short-word false positives
    tokens = re.findall(r"[A-Z]?[a-z]{3,}|[A-Z]{4,}", password)
    matches = sum(1 for token in tokens if token.lower() in dictionary)

    return {
        "category": "dictionary",
        "source": "custom",
        "detected": matches > 0,
        "dataset_available": True,
        "word_matches": matches,
    }
