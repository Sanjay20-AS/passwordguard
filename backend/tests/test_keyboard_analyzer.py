from app.analyzers.keyboard_analyzer import analyze_keyboard_patterns


def test_keyboard_patterns_detected() -> None:
    assert analyze_keyboard_patterns("myQwertyPass")["detected"] is True
    assert analyze_keyboard_patterns("asdfgh123")["detected"] is True


def test_no_keyboard_patterns() -> None:
    assert analyze_keyboard_patterns("K9#mP2$vL8")["detected"] is False
