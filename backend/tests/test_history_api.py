from fastapi.testclient import TestClient

from app.api import analyze as analyze_module
from app.database.db import init_db
from app.database.history_repository import clear_history_records
from app.main import app

client = TestClient(app)


def test_history_endpoints_and_privacy() -> None:
    init_db()
    clear_history_records()

    pw = "SyntheticHistory!2026"
    pi = ["SyntheticPerson"]
    analyze_res = client.post(
        "/api/v1/analyze",
        json={"password": pw, "personal_info": pi},
    )
    assert analyze_res.status_code == 200
    assert analyze_res.json()["history_saved"] is True

    list_res = client.get("/api/v1/history?limit=10")
    assert list_res.status_code == 200
    records = list_res.json()["records"]
    assert len(records) == 1
    assert pw not in list_res.text
    assert "SyntheticPerson" not in list_res.text

    rec_id = records[0]["id"]
    del_res = client.delete(f"/api/v1/history/{rec_id}")
    assert del_res.status_code == 200
    assert del_res.json() == {"deleted": True, "id": rec_id}

    missing_res = client.delete(f"/api/v1/history/{rec_id}")
    assert missing_res.status_code == 404

    client.post("/api/v1/analyze", json={"password": "AnotherSynthetic!99"})
    clear_res = client.delete("/api/v1/history")
    assert clear_res.status_code == 200
    assert clear_res.json()["cleared"] is True
    assert client.get("/api/v1/history").json()["records"] == []


def test_analyze_succeeds_when_history_save_fails(monkeypatch) -> None:
    def _fail_insert(_record):
        raise RuntimeError("db write failed")

    monkeypatch.setattr(analyze_module, "insert_history_record", _fail_insert)
    res = client.post("/api/v1/analyze", json={"password": "SyntheticStrong!99"})
    assert res.status_code == 200
    data = res.json()
    assert data["history_saved"] is False
    assert 0 <= data["score"] <= 100


def test_history_validation_rejects_invalid_limit_and_id() -> None:
    assert client.get("/api/v1/history?limit=101").status_code == 422
    assert client.get("/api/v1/history?limit=0").status_code == 422
    assert client.delete("/api/v1/history/0").status_code == 422
    assert client.delete("/api/v1/history/-1").status_code == 422
