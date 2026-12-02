import re
from pathlib import Path
from typing import Any, Optional

_DEFAULT_DATASET = (
    Path(__file__).resolve().parents[3] / "data" / "common_passwords.txt"
)


def _load_wordlist(path: Path) -> tuple[bool, set[str]]:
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


def analyze_common_password(
    password: str, dataset_path: Optional[Path] = None
) -> dict[str, Any]:
    """Check password against a local common-password dataset."""
    path = Path(dataset_path) if dataset_path is not None else _DEFAULT_DATASET
    available, common_set = _load_wordlist(path)

    if not available or not password:
        return {
            "category": "common_password",
            "source": "custom",
            "detected": False,
            "dataset_available": available,
            "match_type": None,
        }

    lowered = password.lower()
    if lowered in common_set:
        return {
            "category": "common_password",
            "source": "custom",
            "detected": True,
            "dataset_available": True,
            "match_type": "exact",
        }

    # Check predictable variation: stripping trailing digits/symbols
    stripped = re.sub(r"[\d!@#$%^&*()_+\-=\[\]{};':\",./<>?\\|`~]+$", "", lowered)
    if stripped and stripped != lowered and stripped in common_set:
        return {
            "category": "common_password",
            "source": "custom",
            "detected": True,
            "dataset_available": True,
            "match_type": "variation",
        }

    return {
        "category": "common_password",
        "source": "custom",
        "detected": False,
        "dataset_available": True,
        "match_type": None,
    }
