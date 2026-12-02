from fastapi.testclient import TestClient

from app.api import analyze as analyze_module
from app.main import app

client = TestClient(app)


def test_analyze_success_and_privacy() -> None:
    pw = "SyntheticPassphrase!2026"
    pi = ["SyntheticUser"]
    response = client.post(
        "/api/v1/analyze",
        json={"password": pw, "personal_info": pi},
    )
    assert response.status_code == 200
    data = response.json()
    assert 0 <= data["score"] <= 100
    assert data["classification"] in {
        "VERY WEAK",
        "WEAK",
        "MODERATE",
        "STRONG",
        "VERY STRONG",
    }
    assert "length" in data
    assert "character_diversity" in data
    assert "estimate" in data
    assert "recommendations" in data
    assert "passphrase_guidance" in data
    assert pw not in response.text
    assert "SyntheticUser" not in response.text


def test_analyze_rejects_empty_missing_non_string_and_too_long() -> None:
    empty_res = client.post("/api/v1/analyze", json={"password": ""})
    assert empty_res.status_code == 422

    missing_res = client.post("/api/v1/analyze", json={})
    assert missing_res.status_code == 422

    non_str_res = client.post("/api/v1/analyze", json={"password": 123456})
    assert non_str_res.status_code == 422
    assert "123456" not in non_str_res.text

    too_long_pw = "A" * 257
    long_res = client.post("/api/v1/analyze", json={"password": too_long_pw})
    assert long_res.status_code == 422
    assert too_long_pw not in long_res.text


def test_analyze_unexpected_service_error_sanitized(monkeypatch) -> None:
    secret_pw = "SyntheticSecret!99"

    def _boom(_pw: str, personal_info=None):
        raise RuntimeError(f"boom for {secret_pw}")

    monkeypatch.setattr(analyze_module, "analyze_password", _boom)
    res = client.post("/api/v1/analyze", json={"password": secret_pw})
    assert res.status_code == 500
    assert res.json() == {
        "detail": "Password analysis failed due to an internal error."
    }
    assert secret_pw not in res.text
    assert "boom" not in res.text


def test_cors_allows_configured_origin_and_blocks_unapproved() -> None:
    allowed = client.post(
        "/api/v1/analyze",
        json={"password": "SyntheticStrong!99"},
        headers={"Origin": "http://localhost:5173"},
    )
    assert allowed.status_code == 200
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:5173"

    blocked = client.post(
        "/api/v1/analyze",
        json={"password": "SyntheticStrong!99"},
        headers={"Origin": "http://evil.example.com"},
    )
    assert blocked.status_code == 200
    assert "access-control-allow-origin" not in blocked.headers


def test_analyze_500_has_no_exception_chaining(monkeypatch) -> None:
    import pytest
    from fastapi import HTTPException
    from app.schemas.analyze import AnalyzeRequest

    def _boom(_pw: str, personal_info=None):
        raise RuntimeError("sensitive internal detail")

    monkeypatch.setattr(analyze_module, "analyze_password", _boom)
    with pytest.raises(HTTPException) as exc_info:
        analyze_module.analyze_password_endpoint(
            AnalyzeRequest(password="SyntheticStrong!99")
        )
    assert exc_info.value.status_code == 500
    assert exc_info.value.__cause__ is None
    assert exc_info.value.__suppress_context__ is True


def test_analyze_rejects_oversized_body_with_413() -> None:
    oversized_pw = "A" * 17000
    res = client.post("/api/v1/analyze", json={"password": oversized_pw})
    assert res.status_code == 413
    assert res.json() == {"detail": "Request payload too large."}
    assert oversized_pw not in res.text


def test_analyze_stops_reading_stream_when_exceeding_16kib() -> None:
    import asyncio
    from app.main import LimitAnalyzeBodyMiddleware

    chunks_read = 0

    async def fake_app(_scope, receive, _send):
        nonlocal chunks_read
        while True:
            msg = await receive()
            chunks_read += 1
            if not msg.get("more_body", False):
                break

    async def fake_receive():
        return {
            "type": "http.request",
            "body": b"x" * 9000,
            "more_body": True,
        }

    sent = []

    async def fake_send(message):
        sent.append(message)

    middleware = LimitAnalyzeBodyMiddleware(fake_app)
    scope = {"type": "http", "method": "POST", "path": "/api/v1/analyze", "headers": []}
    asyncio.run(middleware(scope, fake_receive, fake_send))

    # 1st chunk (9000 B) passes; 2nd chunk (18000 B > 16384 B) triggers immediate 413
    assert chunks_read == 1
    assert sent[0]["status"] == 413


def test_analyze_rejects_oversized_body_with_inaccurate_content_length() -> None:
    import asyncio
    from app.main import LimitAnalyzeBodyMiddleware

    oversized_pw = "B" * 17000
    payload = f'{{"password": "{oversized_pw}"}}'.encode("utf-8")

    async def fake_app(_scope, receive, _send):
        while True:
            msg = await receive()
            if not msg.get("more_body", False):
                break

    async def fake_receive():
        return {"type": "http.request", "body": payload, "more_body": False}

    sent = []

    async def fake_send(message):
        sent.append(message)

    middleware = LimitAnalyzeBodyMiddleware(fake_app)
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/v1/analyze",
        "headers": [(b"content-length", b"10")],
    }
    asyncio.run(middleware(scope, fake_receive, fake_send))
    assert sent[0]["status"] == 413
    assert b"Request payload too large." in sent[1]["body"]
    assert oversized_pw.encode("utf-8") not in sent[1]["body"]


def test_analyze_stops_reading_stream_when_exceeding_16kib() -> None:
    import asyncio
    from app.main import LimitAnalyzeBodyMiddleware

    chunks_read = 0

    async def fake_app(_scope, receive, _send):
        nonlocal chunks_read
        while True:
            msg = await receive()
            chunks_read += 1
            if not msg.get("more_body", False):
                break

    async def fake_receive():
        return {
            "type": "http.request",
            "body": b"x" * 9000,
            "more_body": True,
        }

    sent = []

    async def fake_send(message):
        sent.append(message)

    middleware = LimitAnalyzeBodyMiddleware(fake_app)
    scope = {"type": "http", "method": "POST", "path": "/api/v1/analyze", "headers": []}
    asyncio.run(middleware(scope, fake_receive, fake_send))

    # 1st chunk (9000 B) passes; 2nd chunk (18000 B > 16384 B) triggers immediate 413
    assert chunks_read == 1
    assert sent[0]["status"] == 413
