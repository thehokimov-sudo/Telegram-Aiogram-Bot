import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "kino.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kino (
                code TEXT PRIMARY KEY,
                file_id TEXT NOT NULL
            )
        """)
        conn.commit()


def save_kino(code: str, file_id: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO kino (code, file_id) VALUES (?, ?)",
            (code, file_id),
        )
        conn.commit()


def get_kino(code: str) -> str | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT file_id FROM kino WHERE code = ?", (code,)
        ).fetchone()
        return row["file_id"] if row else None


def delete_kino(code: str) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM kino WHERE code = ?", (code,))
        conn.commit()
        return cursor.rowcount > 0


def count_kino() -> int:
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) as total FROM kino").fetchone()
        return row["total"]
