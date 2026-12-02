from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from app.database.db import get_connection

MAX_HISTORY_RECORDS = 100


def _row_to_dict(row: Any) -> dict[str, Any]:
    return {
        "id": int(row["id"]),
        "created_at": str(row["created_at"]),
        "score": int(row["score"]),
        "classification": str(row["classification"]),
        "password_length": int(row["password_length"]),
        "diversity_count": int(row["diversity_count"]),
        "common_password_detected": bool(row["common_password_detected"]),
        "repetition_detected": bool(row["repetition_detected"]),
        "sequence_detected": bool(row["sequence_detected"]),
        "keyboard_detected": bool(row["keyboard_detected"]),
        "dictionary_detected": bool(row["dictionary_detected"]),
        "scoring_limited": bool(row["scoring_limited"]),
    }


def insert_history_record(
    record: dict[str, Any], db_path: Optional[Path] = None
) -> int:
    """Insert an allowlisted aggregate record and prune beyond 100 records atomically."""
    conn = get_connection(db_path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        created_at = datetime.now(timezone.utc).isoformat()
        cursor = conn.execute(
            """
            INSERT INTO analysis_history (
                created_at,
                score,
                classification,
                password_length,
                diversity_count,
                common_password_detected,
                repetition_detected,
                sequence_detected,
                keyboard_detected,
                dictionary_detected,
                scoring_limited
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                int(record["score"]),
                str(record["classification"]),
                int(record["password_length"]),
                int(record["diversity_count"]),
                int(bool(record["common_password_detected"])),
                int(bool(record["repetition_detected"])),
                int(bool(record["sequence_detected"])),
                int(bool(record["keyboard_detected"])),
                int(bool(record["dictionary_detected"])),
                int(bool(record["scoring_limited"])),
            ),
        )
        record_id = int(cursor.lastrowid)
        conn.execute(
            """
            DELETE FROM analysis_history
            WHERE id NOT IN (
                SELECT id FROM analysis_history
                ORDER BY created_at DESC, id DESC
                LIMIT ?
            )
            """,
            (MAX_HISTORY_RECORDS,),
        )
        conn.commit()
        return record_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def list_history_records(
    limit: int = MAX_HISTORY_RECORDS, db_path: Optional[Path] = None
) -> list[dict[str, Any]]:
    """Return recent aggregate history records newest first."""
    safe_limit = max(1, min(MAX_HISTORY_RECORDS, int(limit)))
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT
                id,
                created_at,
                score,
                classification,
                password_length,
                diversity_count,
                common_password_detected,
                repetition_detected,
                sequence_detected,
                keyboard_detected,
                dictionary_detected,
                scoring_limited
            FROM analysis_history
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (safe_limit,),
        ).fetchall()
        return [_row_to_dict(row) for row in rows]
    finally:
        conn.close()


def delete_history_record(
    record_id: int, db_path: Optional[Path] = None
) -> bool:
    """Delete a single history record by ID. Returns True if a row was deleted."""
    conn = get_connection(db_path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        cursor = conn.execute(
            "DELETE FROM analysis_history WHERE id = ?",
            (int(record_id),),
        )
        conn.commit()
        return cursor.rowcount > 0
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def clear_history_records(db_path: Optional[Path] = None) -> int:
    """Delete all records from analysis_history without dropping the table."""
    conn = get_connection(db_path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        cursor = conn.execute("DELETE FROM analysis_history")
        conn.commit()
        return int(cursor.rowcount)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
