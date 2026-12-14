import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
DB_PATH = os.getenv("DB_PATH", "bot.db")

# Menyudagi o'yin tugmasi uchun sayt manzili
GAME_URL = os.getenv("GAME_URL", "").strip()
if not GAME_URL.startswith("https://"):
    GAME_URL = ""

# Gemini kaliti bo'lsagina AI funksiyalari yoqiladi
AI_ENABLED = bool(GEMINI_API_KEY) and not GEMINI_API_KEY.startswith("bu_yerga")

if not BOT_TOKEN or BOT_TOKEN.startswith("bu_yerga"):
    raise SystemExit(
        ".env faylida BOT_TOKEN to'ldirilmagan."
    )