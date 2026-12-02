from app.analyzers.character_analyzer import analyze_characters


def test_mixed_character_classes() -> None:
    res = analyze_characters("Abc123!@#")
    assert res["has_uppercase"] is True
    assert res["has_lowercase"] is True
    assert res["has_digit"] is True
    assert res["has_symbol"] is True
    assert res["diversity_count"] == 4
    assert res["unique_count"] == 9
    assert res["detected"] is False


def test_low_diversity_and_spaces() -> None:
    res = analyze_characters("only lowercase words")
    assert res["has_lowercase"] is True
    assert res["has_whitespace"] is True
    assert res["has_uppercase"] is False
    assert res["diversity_count"] == 1
    assert res["detected"] is True
