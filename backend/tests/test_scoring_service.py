import math

from app.analyzers.analysis_engine import analyze_password
from app.services.scoring_service import (
    calculate_score,
    classify_score,
    estimate_guesswork,
)


def test_classification_boundaries() -> None:
    assert classify_score(0) == "VERY WEAK"
    assert classify_score(19) == "VERY WEAK"
    assert classify_score(20) == "WEAK"
    assert classify_score(39) == "WEAK"
    assert classify_score(40) == "MODERATE"
    assert classify_score(59) == "MODERATE"
    assert classify_score(60) == "STRONG"
    assert classify_score(79) == "STRONG"
    assert classify_score(80) == "VERY STRONG"
    assert classify_score(100) == "VERY STRONG"


def test_empty_short_common_and_predictable_passwords() -> None:
    empty_res = calculate_score(analyze_password(""))
    assert empty_res["score"] == 0
    assert empty_res["classification"] == "VERY WEAK"

    short_res = calculate_score(analyze_password("aB1!"))
    assert short_res["score"] < 40

    common_res = calculate_score(analyze_password("password"))
    assert common_res["score"] == 0
    assert common_res["penalties"]["common_password"] == -30

    predictable = calculate_score(analyze_password("Password123!"))
    assert predictable["score"] < 40
    assert predictable["classification"] in ("VERY WEAK", "WEAK")


def test_long_passphrase_and_strong_synthetic_password() -> None:
    passphrase = calculate_score(
        analyze_password("correct horse battery staple")
    )
    assert passphrase["score"] >= 60
    assert passphrase["classification"] in ("STRONG", "VERY STRONG")

    strong = calculate_score(analyze_password("K9#mP2$vL8qR!zX4@wN7"))
    assert strong["score"] >= 80
    assert strong["classification"] == "VERY STRONG"
    assert strong["scoring_limited"] is False


def test_zxcvbn_unavailable_and_invalid_estimates() -> None:
    analysis = analyze_password("K9#mP2$vL8qR!zX4@wN7")
    analysis["zxcvbn"] = {"available": False, "guesses_log10": None}
    limited = calculate_score(analysis)
    assert limited["scoring_limited"] is True
    assert limited["score"] <= 59
    assert limited["classification"] in ("VERY WEAK", "WEAK", "MODERATE")
    assert limited["estimate"]["available"] is False
    assert limited["estimate"]["estimated_guesswork_bits"] is None

    for bad_val in (-1.0, math.nan, math.inf, -math.inf, "bad", None, True):
        est = estimate_guesswork({"available": True, "guesses_log10": bad_val})
        assert est["available"] is False
        assert est["estimated_guesswork_bits"] is None


def test_determinism_and_privacy() -> None:
    pw = "MyAlexMercer99!"
    pi = ["AlexMercer"]
    res1 = calculate_score(analyze_password(pw, personal_info=pi))
    res2 = calculate_score(analyze_password(pw, personal_info=pi))
    assert res1 == res2
    serialized = str(res1)
    assert pw not in serialized
    assert "AlexMercer" not in serialized


def test_individual_weakness_penalties() -> None:
    expected = {
        "repetition": -8,
        "sequence": -8,
        "keyboard_pattern": -8,
        "dictionary": -8,
        "personal_info": -10,
    }
    for key, penalty in expected.items():
        analysis = {
            "length": {"length": 16, "is_empty": False, "is_short": False},
            "character_diversity": {"diversity_count": 4},
            "zxcvbn": {"available": True, "guesses_log10": 10.0},
            "common_password": {"detected": False},
            "repetition": {"detected": False},
            "sequence": {"detected": False},
            "keyboard_pattern": {"detected": False},
            "dictionary": {"detected": False},
            "personal_info": {"detected": False},
        }
        analysis[key] = {"detected": True}
        result = calculate_score(analysis)
        assert result["penalties"][key] == penalty
        assert result["penalties"]["total"] == penalty
