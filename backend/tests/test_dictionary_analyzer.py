from pathlib import Path

from app.analyzers.dictionary_analyzer import analyze_dictionary


def test_dictionary_word_detected() -> None:
    res = analyze_dictionary("MySummer2026!")
    assert res["detected"] is True
    assert res["word_matches"] >= 1


def test_dictionary_negative_and_missing_dataset(tmp_path: Path) -> None:
    neg = analyze_dictionary("K9#mP2$vL8")
    assert neg["detected"] is False
    assert neg["word_matches"] == 0

    missing = analyze_dictionary("summer", dataset_path=tmp_path / "missing.txt")
    assert missing["detected"] is False
    assert missing["dataset_available"] is False
