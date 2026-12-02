from app.analyzers.repetition_analyzer import analyze_repetition


def test_repeated_characters() -> None:
    res = analyze_repetition("aaaXYZ1111")
    assert res["detected"] is True
    assert res["repeated_char_runs"] == 2


def test_repeated_sequences() -> None:
    res = analyze_repetition("abcabc121212")
    assert res["detected"] is True
    assert res["repeated_sequence_runs"] >= 2


def test_no_repetition() -> None:
    res = analyze_repetition("K9#mP2$vL8")
    assert res["detected"] is False
    assert res["repeated_char_runs"] == 0
    assert res["repeated_sequence_runs"] == 0
