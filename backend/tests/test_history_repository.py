from pathlib import Path

from app.database.db import get_connection, init_db
from app.database.history_repository import (
    clear_history_records,
    delete_history_record,
    insert_history_record,
    list_history_records,
)


def _sample_record(score: int = 75) -> dict:
    return {
        "score": score,
        "classification": "STRONG",
        "password_length": 16,
        "diversity_count": 4,
        "common_password_detected": False,
        "repetition_detected": False,
        "sequence_detected": False,
        "keyboard_detected": False,
        "dictionary_detected": False,
        "scoring_limited": False,
    }


def test_history_table_and_retention_limit(tmp_path: Path) -> None:
    db_file = tmp_path / "history_test.db"
    init_db(db_file)

    for i in range(105):
        insert_history_record(_sample_record(score=i % 101), db_path=db_file)

    records = list_history_records(limit=100, db_path=db_file)
    assert len(records) == 100
    assert records[0]["id"] > records[-1]["id"]

    # Verify only approved columns exist
    conn = get_connection(db_file)
    try:
        cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(analysis_history)").fetchall()
        }
        assert cols == {
            "id",
            "created_at",
            "score",
            "classification",
            "password_length",
            "diversity_count",
            "common_password_detected",
            "repetition_detected",
            "sequence_detected",
            "keyboard_detected",
            "dictionary_detected",
            "scoring_limited",
        }
    finally:
        conn.close()


def test_delete_individual_and_clear_all(tmp_path: Path) -> None:
    db_file = tmp_path / "history_del.db"
    init_db(db_file)
    rec_id = insert_history_record(_sample_record(score=88), db_path=db_file)
    insert_history_record(_sample_record(score=65), db_path=db_file)

    assert delete_history_record(rec_id, db_path=db_file) is True
    assert delete_history_record(rec_id, db_path=db_file) is False
    assert len(list_history_records(db_path=db_file)) == 1

    cleared = clear_history_records(db_path=db_file)
    assert cleared == 1
    assert list_history_records(db_path=db_file) == []


def test_concurrent_insertions_respect_retention_limit(tmp_path: Path) -> None:
    from concurrent.futures import ThreadPoolExecutor

    db_file = tmp_path / "history_concurrent.db"
    init_db(db_file)

    def _worker(worker_id: int) -> list[int]:
        ids = []
        for i in range(6):
            ids.append(
                insert_history_record(
                    _sample_record(score=(worker_id * 10 + i) % 101),
                    db_path=db_file,
                )
            )
        return ids

    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(_worker, range(20)))

    assert sum(len(r) for r in results) == 120
    records = list_history_records(limit=100, db_path=db_file)
    assert len(records) == 100
    ids = [r["id"] for r in records]
    assert len(set(ids)) == 100
    assert ids == sorted(ids, reverse=True)
