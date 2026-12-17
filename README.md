# Bilim darajasi Telegram boti

CEFR, TOEFL, SAT va Milliy sertifikat bo'yicha daraja aniqlash testlari va Claude yordamchisi (faqat o'quv fanlari).

## Ishga tushirish

1. Python 3.10+ o'rnating.
2. Kutubxonalarni o'rnating:
   `pip install -r requirements.txt`
3. `.env.example` faylidan `.env` nomli nusxa yarating va to'ldiring:
   - `BOT_TOKEN`: Telegramdagi @BotFather orqali olinadi
   - `ANTHROPIC_API_KEY`: console.anthropic.com saytidan olinadi
   - `ANTHROPIC_MODEL`: ixtiyoriy (standart: `claude-sonnet-5-5`)
4. Botni ishga tushiring:
   `python bot.py`
5. Telegramda botingizni oching va `/start` bosing.

## Fayllar

- `bot.py`: Telegram qismi (menyu, testlar, savol-javob)
- `ai.py`: Claude bilan ishlash (savol yaratish va o'qituvchi rejimi)
- `db.py`: SQLite ma'lumotlar bazasi (til va natijalar)
- `config.py`: sozlamalar
