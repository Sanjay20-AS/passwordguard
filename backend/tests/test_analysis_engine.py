from app.analyzers import zxcvbn_analyzer
from app.analyzers.analysis_engine import analyze_password


def test_combined_analysis_engine_and_privacy() -> None:
    pw = "SyntheticSummer123!"
    personal = ["SyntheticUser"]
    result = analyze_password(pw, personal_info=personal)

    assert "findings" in result
    assert len(result["findings"]) == 9
    assert result["zxcvbn"]["source"] == "zxcvbn"
    assert result["zxcvbn"]["available"] is True
    assert result["dictionary"]["detected"] is True
    assert result["sequence"]["detected"] is True

    serialized = str(result)
    assert pw not in serialized
    assert "SyntheticUser" not in serialized


def test_unavailable_zxcvbn_handled_gracefully(monkeypatch) -> None:
    monkeypatch.setattr(zxcvbn_analyzer, "_zxcvbn_fn", None)
    result = analyze_password("K9#mP2$vL8qR")
    assert result["zxcvbn"]["available"] is False
    assert result["zxcvbn"]["zxcvbn_score"] is None


def test_zxcvbn_runtime_exception_sanitized(monkeypatch) -> None:
    synthetic_pw = "SyntheticSecret99!"

    def _raise_error(_password: str) -> None:
        raise RuntimeError(f"internal failure for {synthetic_pw}")

    monkeypatch.setattr(zxcvbn_analyzer, "_zxcvbn_fn", _raise_error)
    result = analyze_password(synthetic_pw)
    assert result["zxcvbn"]["available"] is False
    assert result["zxcvbn"]["detected"] is False
    assert result["zxcvbn"]["zxcvbn_score"] is None
    serialized = str(result)
    assert synthetic_pw not in serialized
    assert "internal failure" not in serialized
