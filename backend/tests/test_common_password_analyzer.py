from pathlib import Path

from app.analyzers.common_password_analyzer import analyze_common_password


def test_common_password_exact_and_variation() -> None:
    exact = analyze_common_password("Password")
    assert exact["detected"] is True
    assert exact["match_type"] == "exact"

    variation = analyze_common_password("dragon99!")
    assert variation["detected"] is True
    assert variation["match_type"] == "variation"


def test_uncommon_password_and_missing_dataset(tmp_path: Path) -> None:
    uncommon = analyze_common_password("K9#mP2$vL8qR")
    assert uncommon["detected"] is False
    assert uncommon["dataset_available"] is True

    missing = analyze_common_password("password", dataset_path=tmp_path / "missing.txt")
    assert missing["detected"] is False
    assert missing["dataset_available"] is False
