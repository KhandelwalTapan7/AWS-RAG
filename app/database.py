import sqlite3
from contextlib import contextmanager

from app.config import settings


def init_db():
    """Create the usage-log table if it doesn't exist yet."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS query_logs (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp        TEXT NOT NULL,
                query            TEXT NOT NULL,
                answer           TEXT NOT NULL,
                source_chunks    TEXT,     -- JSON-encoded list of {chunk_id, text, score}
                found_in_context INTEGER NOT NULL,  -- 0/1
                latency_ms       REAL NOT NULL,
                top_k            INTEGER NOT NULL
            )
            """
        )
        conn.commit()


@contextmanager
def get_connection():
    conn = sqlite3.connect(settings.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
