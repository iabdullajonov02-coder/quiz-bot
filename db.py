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
        # Eski bazalar uchun: profil ustunlarini qo'shamiz (ma'lumot yo'qolmaydi)
        cols = {row[1] for row in c.execute("PRAGMA table_info(users)")}
        if "name" not in cols:
            c.execute("ALTER TABLE users ADD COLUMN name TEXT")
        if "phone" not in cols:
            c.execute("ALTER TABLE users ADD COLUMN phone TEXT")
        c.commit()


# ---------- profil ----------

CEFR_ORDER = ["Pre-A1", "A1", "A2", "B1", "B2", "C1", "C2"]


def get_profile(user_id: int):
    """(ism, telefon) yoki profil to'ldirilmagan bo'lsa None."""
    with closing(_conn()) as c:
        row = c.execute(
            "SELECT name, phone FROM users WHERE user_id=?", (user_id,)
        ).fetchone()
    if not row or not row[0] or not row[1]:
        return None
    return row


def save_profile(user_id: int, name: str, phone: str):
    with closing(_conn()) as c:
        c.execute(
            "INSERT INTO users(user_id, name, phone) VALUES(?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET name=excluded.name, "
            "phone=excluded.phone",
            (user_id, name, phone),
        )
        c.commit()


def best_result(user_id: int):
    """Eng yuqori foizli test: (exam, subject, correct, total, level) yoki None."""
    with closing(_conn()) as c:
        return c.execute(
            "SELECT exam, subject, correct, total, level FROM results "
            "WHERE user_id=? AND total>0 "
            "ORDER BY CAST(correct AS REAL)/total DESC, id DESC LIMIT 1",
            (user_id,),
        ).fetchone()


def best_cefr(user_id: int):
    """Eng yuqori erishilgan CEFR darajasi yoki None."""
    with closing(_conn()) as c:
        rows = c.execute(
            "SELECT level FROM results WHERE user_id=? AND exam='cefr'",
            (user_id,),
        ).fetchall()
    levels = [r[0] for r in rows if r[0] in CEFR_ORDER]
    return max(levels, key=CEFR_ORDER.index) if levels else None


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