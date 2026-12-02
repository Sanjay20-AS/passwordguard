from app.analyzers.personal_info_analyzer import analyze_personal_info


def test_personal_info_disabled_when_omitted() -> None:
    res = analyze_personal_info("Alex2026!")
    assert res["enabled"] is False
    assert res["detected"] is False


def test_personal_info_match_without_leaking_text() -> None:
    secret_name = "AlexMercer"
    res = analyze_personal_info("MyAlexMercer99!", personal_info=[secret_name])
    assert res["enabled"] is True
    assert res["detected"] is True
    assert res["match_count"] == 1
    assert secret_name not in str(res)
