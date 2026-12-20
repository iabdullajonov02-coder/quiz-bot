import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5").strip()
DB_PATH = os.getenv("DB_PATH", "learning_bot.db")

# Menyudagi o'yin tugmasi uchun sayt manzili
GAME_URL = os.getenv("GAME_URL", "").strip()
if not GAME_URL.startswith("https://"):
    GAME_URL = ""

# Anthropic (Claude) kaliti bo'lsagina AI funksiyalari yoqiladi
AI_ENABLED = bool(ANTHROPIC_API_KEY) and not ANTHROPIC_API_KEY.startswith("bu_yerga")

if not BOT_TOKEN or BOT_TOKEN.startswith("bu_yerga"):
    raise SystemExit(
        ".env faylida BOT_TOKEN to'ldirilmagan."
    )

# Milliy sertifikat rasmiy daraja chegaralari (Rash modeli bo'yicha ball, 2024-yil 1-martdan).
# Manbalar: infoedu.uz, sinovtest.uz, edutalim.uz (Vazirlar Mahkamasi 646-son qarori nizomi)
NATCERT_OFFICIAL = "A+ ≥70 · A 65–69.9 · B+ 60–64.9 · B 55–59.9 · C+ 50–54.9 · C 46–49.9"

# DIQQAT: rasmiy ball Rash modeli bilan hisoblanadi (savol qiyinligi va barcha
# qatnashchilar natijasiga bog'liq), to'g'ri javoblar foizidan to'g'ridan-to'g'ri
# chiqmaydi. Quyidagi foiz chegaralari bot uchun TAXMINIY qo'llanma (rasmiy emas),
# xohlasangiz shu yerda o'zgartiring: (minimal foiz, daraja), kattadan kichikka.
NATCERT_PCT_LEVELS = [(85, "A+"), (75, "A"), (65, "B+"), (55, "B"), (45, "C+"), (35, "C")]
