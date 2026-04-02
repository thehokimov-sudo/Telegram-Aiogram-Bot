import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "kino.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kino (
                code TEXT PRIMARY KEY,
                file_id TEXT NOT NULL
            )
        """)
        conn.commit()
    finally:
        conn.close()


def save_kino(code: str, file_id: str):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT OR REPLACE INTO kino (code, file_id) VALUES (?, ?)",
            (code, file_id),
        )
        conn.commit()
    finally:
        conn.close()


def get_kino(code: str) -> str | None:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT file_id FROM kino WHERE code = ?", (code,)
        ).fetchone()
        return row["file_id"] if row else None
    finally:
        conn.close()


def delete_kino(code: str) -> bool:
    conn = get_connection()
    try:
        cursor = conn.execute("DELETE FROM kino WHERE code = ?", (code,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def count_kino() -> int:
    conn = get_connection()
    try:
        row = conn.execute("SELECT COUNT(*) as total FROM kino").fetchone()
        return row["total"]
    finally:
        conn.close()
