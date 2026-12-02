from typing import Any

try:
    from zxcvbn import zxcvbn as _zxcvbn_fn
except ImportError:
    _zxcvbn_fn = None


def _unavailable_response() -> dict[str, Any]:
    return {
        "category": "zxcvbn",
        "source": "zxcvbn",
        "available": False,
        "detected": False,
        "zxcvbn_score": None,
        "guesses_log10": None,
        "pattern_types": [],
    }


def analyze_with_zxcvbn(password: str) -> dict[str, Any]:
    """Run offline zxcvbn analysis and return sanitized, non-sensitive metrics."""
    if _zxcvbn_fn is None:
        return _unavailable_response()

    if not password:
        return {
            "category": "zxcvbn",
            "source": "zxcvbn",
            "available": True,
            "detected": True,
            "zxcvbn_score": 0,
            "guesses_log10": 0.0,
            "pattern_types": [],
        }

    try:
        result = _zxcvbn_fn(password)
    except Exception:
        return _unavailable_response()
    pattern_types = sorted(
        {
            str(item.get("pattern"))
            for item in result.get("sequence", [])
            if isinstance(item, dict) and item.get("pattern")
        }
    )
    score = int(result.get("score", 0))

    return {
        "category": "zxcvbn",
        "source": "zxcvbn",
        "available": True,
        "detected": score < 3,
        "zxcvbn_score": score,
        "guesses_log10": round(float(result.get("guesses_log10", 0.0)), 2),
        "pattern_types": pattern_types,
    }
