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
    """Initialize the local SQLite database and verify connectivity."""
    conn = get_connection(db_path)
    try:
        conn.execute("SELECT 1")
        conn.commit()
    finally:
        conn.close()
