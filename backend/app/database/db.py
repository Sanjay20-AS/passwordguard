import sqlite3
from pathlib import Path
from typing import Optional

from app.core.config import DATABASE_PATH


def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """Create and return a local SQLite database connection."""
    target_path = Path(db_path) if db_path is not None else DATABASE_PATH
    target_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[Path] = None) -> None:
    """Initialize the local SQLite database and create the analysis_history table."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
                classification TEXT NOT NULL CHECK (
                    classification IN (
                        'VERY WEAK',
                        'WEAK',
                        'MODERATE',
                        'STRONG',
                        'VERY STRONG'
                    )
                ),
                password_length INTEGER NOT NULL CHECK (password_length >= 0),
                diversity_count INTEGER NOT NULL CHECK (diversity_count BETWEEN 0 AND 4),
                common_password_detected INTEGER NOT NULL CHECK (common_password_detected IN (0, 1)),
                repetition_detected INTEGER NOT NULL CHECK (repetition_detected IN (0, 1)),
                sequence_detected INTEGER NOT NULL CHECK (sequence_detected IN (0, 1)),
                keyboard_detected INTEGER NOT NULL CHECK (keyboard_detected IN (0, 1)),
                dictionary_detected INTEGER NOT NULL CHECK (dictionary_detected IN (0, 1)),
                scoring_limited INTEGER NOT NULL CHECK (scoring_limited IN (0, 1))
            )
            """
        )
        conn.commit()
    finally:
        conn.close()
