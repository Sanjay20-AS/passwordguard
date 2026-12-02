from app.analyzers.sequence_analyzer import analyze_sequences


def test_alphabetic_and_numeric_sequences() -> None:
    res = analyze_sequences("abc789zyx321")
    assert res["detected"] is True
    assert res["alphabetic_sequences"] == 2
    assert res["numeric_sequences"] == 2


def test_no_sequences() -> None:
    res = analyze_sequences("K9#mP2$vL8")
    assert res["detected"] is False
    assert res["alphabetic_sequences"] == 0
    assert res["numeric_sequences"] == 0
