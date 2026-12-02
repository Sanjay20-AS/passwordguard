from app.analyzers.length_analyzer import analyze_length


def test_empty_password() -> None:
    res = analyze_length("")
    assert res["length"] == 0
    assert res["is_empty"] is True
    assert res["detected"] is True


def test_short_and_long_passwords() -> None:
    short = analyze_length("abc12")
    assert short["length"] == 5
    assert short["is_short"] is True
    assert short["detected"] is True

    long_pw = analyze_length("A1b2C3d4E5f6G7h8")
    assert long_pw["length"] == 16
    assert long_pw["is_short"] is False
    assert long_pw["detected"] is False


def test_unicode_and_whitespace_length() -> None:
    res = analyze_length("p@ss 🔐 word")
    assert res["length"] == 11
    assert res["is_short"] is False
