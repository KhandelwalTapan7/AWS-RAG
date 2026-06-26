import json
from datetime import datetime, timezone

from app.database import get_connection


def log_query(
    query: str,
    answer: str,
    source_chunks: list,
    found_in_context: bool,
    latency_ms: float,
    top_k: int,
):
    """Persist a single /ask interaction into the usage-log table."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO query_logs
                (timestamp, query, answer, source_chunks, found_in_context, latency_ms, top_k)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                query,
                answer,
                json.dumps(source_chunks),
                int(found_in_context),
                latency_ms,
                top_k,
            ),
        )
        conn.commit()
