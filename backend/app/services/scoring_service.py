import math
from typing import Any, Optional

from app.services.recommendation_service import (
    PASSPHRASE_GUIDANCE,
    generate_recommendations,
)

_GUESSWORK_EXPLANATION = (
    "This is a model-based estimate of guesswork derived from zxcvbn, "
    "not guaranteed Shannon entropy, actual cracking time, or a guarantee against attacks."
)


def classify_score(score: int) -> str:
    """Map a 0-100 score to its strength classification band."""
    if score <= 19:
        return "VERY WEAK"
    if score <= 39:
        return "WEAK"
    if score <= 59:
        return "MODERATE"
    if score <= 79:
        return "STRONG"
    return "VERY STRONG"


def _is_valid_guesses_log10(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value >= 0
    )


def estimate_guesswork(
    zxcvbn_result: Optional[dict[str, Any]],
) -> dict[str, Any]:
    """Compute approximate guesswork bits from zxcvbn guesses_log10."""
    if not isinstance(zxcvbn_result, dict) or not zxcvbn_result.get("available"):
        return {
            "available": False,
            "guesses_log10": None,
            "estimated_guesswork_bits": None,
            "explanation": _GUESSWORK_EXPLANATION,
        }

    guesses_log10 = zxcvbn_result.get("guesses_log10")
    if not _is_valid_guesses_log10(guesses_log10):
        return {
            "available": False,
            "guesses_log10": None,
            "estimated_guesswork_bits": None,
            "explanation": _GUESSWORK_EXPLANATION,
        }

    bits = round(float(guesses_log10) * math.log2(10), 2)
    return {
        "available": True,
        "guesses_log10": round(float(guesses_log10), 2),
        "estimated_guesswork_bits": bits,
        "explanation": _GUESSWORK_EXPLANATION,
    }


def _length_points(length: int) -> int:
    if length <= 7:
        return 0
    if length <= 11:
        return 8
    if length <= 15:
        return 16
    if length <= 19:
        return 24
    return 30


def _guessability_points(guesses_log10: Optional[float], available: bool) -> int:
    if not available or guesses_log10 is None:
        return 0
    if guesses_log10 < 3:
        return 0
    if guesses_log10 < 5:
        return 10
    if guesses_log10 < 8:
        return 20
    if guesses_log10 < 10:
        return 30
    if guesses_log10 < 12:
        return 40
    return 50


def _diversity_points(diversity_count: int) -> int:
    mapping = {0: 0, 1: 2, 2: 5, 3: 8, 4: 10}
    return mapping.get(diversity_count, 0)


def calculate_score(analysis_result: dict[str, Any]) -> dict[str, Any]:
    """Calculate 0-100 score, classification, guesswork estimate, and recommendations."""
    length_info = analysis_result.get("length", {})
    length = int(length_info.get("length", 0))
    is_empty = bool(length_info.get("is_empty", length == 0))

    diversity_count = int(
        analysis_result.get("character_diversity", {}).get("diversity_count", 0)
    )
    estimate = estimate_guesswork(analysis_result.get("zxcvbn"))
    scoring_limited = not estimate["available"]

    if is_empty:
        score = 0
        components = {
            "length": 0,
            "guessability": 0,
            "character_diversity": 0,
            "baseline": 0,
        }
        penalties = {
            "common_password": 0,
            "repetition": 0,
            "sequence": 0,
            "keyboard_pattern": 0,
            "dictionary": 0,
            "personal_info": 0,
            "total": 0,
        }
    else:
        len_pts = _length_points(length)
        guess_pts = _guessability_points(
            estimate["guesses_log10"], estimate["available"]
        )
        div_pts = _diversity_points(diversity_count)
        baseline_pts = 10

        components = {
            "length": len_pts,
            "guessability": guess_pts,
            "character_diversity": div_pts,
            "baseline": baseline_pts,
        }

        penalty_rules = {
            "common_password": -30,
            "repetition": -8,
            "sequence": -8,
            "keyboard_pattern": -8,
            "dictionary": -8,
            "personal_info": -10,
        }
        penalties: dict[str, int] = {}
        total_penalty = 0
        for key, amount in penalty_rules.items():
            if analysis_result.get(key, {}).get("detected"):
                penalties[key] = amount
                total_penalty += amount
            else:
                penalties[key] = 0
        penalties["total"] = total_penalty

        raw_score = len_pts + guess_pts + div_pts + baseline_pts + total_penalty
        score = max(0, min(100, raw_score))
        if scoring_limited:
            score = min(score, 59)

    return {
        "score": score,
        "classification": classify_score(score),
        "score_components": components,
        "penalties": penalties,
        "estimate": estimate,
        "recommendations": generate_recommendations(analysis_result),
        "passphrase_guidance": PASSPHRASE_GUIDANCE,
        "scoring_limited": scoring_limited,
    }
