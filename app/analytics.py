from app.database import get_connection


def get_most_frequent_questions(limit: int = 10):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT query, COUNT(*) AS count
            FROM query_logs
            GROUP BY LOWER(TRIM(query))
            ORDER BY count DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [{"query": r["query"], "count": r["count"]} for r in rows]


def get_no_answer_queries(limit: int = 20):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT query FROM query_logs
            WHERE found_in_context = 0
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        count_row = conn.execute(
            "SELECT COUNT(*) AS c FROM query_logs WHERE found_in_context = 0"
        ).fetchone()
    return [r["query"] for r in rows], count_row["c"]


def get_average_latency():
    with get_connection() as conn:
        row = conn.execute("SELECT AVG(latency_ms) AS avg_latency FROM query_logs").fetchone()
    return row["avg_latency"] or 0.0


def get_total_queries():
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS c FROM query_logs").fetchone()
    return row["c"]


def get_full_analytics():
    no_answer_queries, no_answer_count = get_no_answer_queries()
    return {
        "total_queries": get_total_queries(),
        "most_frequent_questions": get_most_frequent_questions(),
        "no_answer_queries": no_answer_queries,
        "no_answer_count": no_answer_count,
        "average_latency_ms": round(get_average_latency(), 2),
    }
