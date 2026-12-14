import sqlite3
from contextlib import closing

from config import DB_PATH


def _conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with closing(_conn()) as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            "user_id INTEGER PRIMARY KEY, lang TEXT NOT NULL DEFAULT 'uz')"
        )
        c.execute(
            "CREATE TABLE IF NOT EXISTS results ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, "
            "exam TEXT NOT NULL, subject TEXT, correct INTEGER NOT NULL, "
            "total INTEGER NOT NULL, level TEXT, "
            "created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        c.commit()


def get_lang(user_id: int):
    with closing(_conn()) as c:
        row = c.execute(
            "SELECT lang FROM users WHERE user_id=?", (user_id,)
        ).fetchone()
    return row[0] if row else None


def set_lang(user_id: int, lang: str):
    with closing(_conn()) as c:
        c.execute(
            "INSERT INTO users(user_id, lang) VALUES(?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET lang=excluded.lang",
            (user_id, lang),
        )
        c.commit()


def save_result(user_id, exam, subject, correct, total, level):
    with closing(_conn()) as c:
        c.execute(
            "INSERT INTO results(user_id, exam, subject, correct, total, level) "
            "VALUES(?, ?, ?, ?, ?, ?)",
            (user_id, exam, subject, correct, total, level),
        )
        c.commit()


def last_results(user_id: int, limit: int = 10):
    with closing(_conn()) as c:
        return c.execute(
            "SELECT exam, subject, correct, total, level, created FROM results "
            "WHERE user_id=? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()