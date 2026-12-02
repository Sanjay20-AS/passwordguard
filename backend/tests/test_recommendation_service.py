from app.analyzers.analysis_engine import analyze_password
from app.services.recommendation_service import (
    PASSPHRASE_GUIDANCE,
    generate_recommendations,
)


def test_recommendations_for_weak_patterns_and_priority() -> None:
    analysis = analyze_password("aaa123qwerty", personal_info=["qwerty"])
    recs = generate_recommendations(analysis)
    priorities = [r["priority"] for r in recs]
    assert priorities == sorted(
        priorities, key=lambda p: {"high": 0, "medium": 1, "low": 2}[p]
    )
    categories = {r["category"] for r in recs}
    assert "personal_info" in categories
    assert "repetition" in categories
    assert "sequence" in categories
    assert "keyboard_pattern" in categories
    assert "qwerty" not in str(recs)


def test_recommendations_deduplication_and_strong_message() -> None:
    strong_analysis = analyze_password("K9#mP2$vL8qR!zX4@wN7")
    recs = generate_recommendations(strong_analysis)
    assert len(recs) == 1
    assert recs[0]["priority"] == "low"
    assert "password manager" in recs[0]["message"].lower()
    assert len(PASSPHRASE_GUIDANCE) >= 5


def test_zxcvbn_detected_prevents_positive_message() -> None:
    analysis = {
        "length": {"length": 14, "is_empty": False, "is_short": False},
        "common_password": {"detected": False},
        "personal_info": {"detected": False},
        "repetition": {"detected": False},
        "sequence": {"detected": False},
        "keyboard_pattern": {"detected": False},
        "dictionary": {"detected": False},
        "zxcvbn": {"available": True, "detected": True},
    }
    recs = generate_recommendations(analysis)
    assert len(recs) == 1
    assert recs[0]["category"] == "zxcvbn"
    assert recs[0]["priority"] == "medium"
    assert "password manager" not in recs[0]["message"].lower()
