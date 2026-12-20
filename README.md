Bilim darajasi Telegram boti

CEFR, TOEFL, SAT va Milliy sertifikat bo'yicha daraja aniqlash testlari va Claude yordamchisi (faqat o'quv fanlari).

Ishga tushirish
Python 3.10+ o'rnating.
Kutubxonalarni o'rnating: pip install -r requirements.txt
.env.example faylidan .env nomli nusxa yarating va to'ldiring:
BOT_TOKEN: Telegramdagi @BotFather orqali olinadi
ANTHROPIC_API_KEY: console.anthropic.com saytidan olinadi
ANTHROPIC_MODEL: ixtiyoriy (standart: claude-sonnet-5-5)
Botni ishga tushiring: python bot.py
Telegramda botingizni oching va /start bosing.
Fayllar
bot.py: Telegram qismi (menyu, testlar, savol-javob)
ai.py: Claude bilan ishlash (savol yaratish va o'qituvchi rejimi)
db.py: SQLite ma'lumotlar bazasi (til va natijalar)
config.py: sozlamalar
bank.py: tayyor savollar bazasini o'qiydi
questions/: savollar banki, papka nomi imtihonni, fayl nomi fanni bildiradi:
questions/cefr/cefr.json
questions/toefl/toefl.json
questions/sat/sat_math.json, sat_rw.json
questions/natcert/natcert_math.json, natcert_physics.json, natcert_native.json, natcert_chemistry.json, natcert_biology.json, natcert_history.json, natcert_english.json
Papka nomi: cefr, toefl, sat, natcert (yoki milliy sertifikat). Fayl nomida fan so'zi bo'lsa yetadi (math, matematika, fizika, kimyo, tarix, ona_tili...). Bo'sh joy, _, - va katta-kichik harf farq qilmaydi.