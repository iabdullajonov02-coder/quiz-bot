# Learning Bot — OpenAI API migratsiyasi

Ushbu paket mavjud `ai.py`, `config.py` va `requirements.txt` fayllarini OpenAI API bilan ishlashga moslaydi. `bot.py` dagi handlerlar va `ask_tutor` / `generate_questions` interfeyslari o'zgarmaydi.

## O'rnatish

1. Avval BotFather orqali oshkor bo'lgan eski Telegram bot tokenini bekor qiling va yangisini oling.
2. Arxivdagi `ai.py`, `config.py`, `requirements.txt` fayllarini loyihangizdagi shu nomli fayllar bilan almashtiring.
3. Terminalda loyiha papkasida ishga tushiring:
   `pip install -r requirements.txt`
4. `.env` faylingizni yangilang. `.env.example` dagi formatdan foydalaning:
   - `BOT_TOKEN` — BotFather'dan olingan yangi token
   - `OPENAI_API_KEY` — OpenAI API dashboard'dan yaratilgan maxfiy kalit
   - `OPENAI_MODEL=gpt-5.5`
5. Botni qayta ishga tushiring: `python bot.py`

`bot.py` ni o'zgartirish shart emas: undagi `ai.ask_tutor(...)` va `ai.generate_questions(...)` chaqiruvlari saqlangan.

Eslatma: ChatGPT ilovasiga obuna bo'lish OpenAI API krediti bilan bir xil emas. API ishlatish alohida hisob-kitob qilinishi mumkin. API kalit va Telegram tokenini hech kimga yubormang; `.env` faylini ommaga joylamang.
