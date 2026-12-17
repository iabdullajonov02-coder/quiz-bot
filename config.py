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