from pathlib import Path

from app.database.db import get_connection, init_db


def test_sqlite_initialization(tmp_path: Path) -> None:
    test_db = tmp_path / "test_passwordguard.db"
    init_db(test_db)
    assert test_db.exists()

    conn = get_connection(test_db)
    try:
        row = conn.execute("SELECT 1 AS ok").fetchone()
        assert row["ok"] == 1
    finally:
        conn.close()
