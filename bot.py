import asyncio
import logging
from urllib.parse import quote

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    WebAppInfo,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

import ai
import bank
import db
from config import (
    AI_ENABLED,
    BOT_TOKEN,
    GAME_URL,
    NATCERT_OFFICIAL,
    NATCERT_PCT_LEVELS,
)

logging.basicConfig(level=logging.INFO)
dp = Dispatcher(storage=MemoryStorage())

# Bot username (main() da to'ldiriladi), "do'stga ulashish" havolasi uchun
BOT_USERNAME = ""


class S(StatesGroup):
    testing = State()
    review = State()
    tutor = State()
    lesson = State()
    reg_name = State()
    reg_phone = State()


EXAMS = {"cefr": "CEFR", "toefl": "TOEFL", "sat": "SAT", "natcert": None}

SUBJECTS = {
    "natcert": {
        "english": {"uz": "Ingliz tili", "en": "English"},
        "math": {"uz": "Matematika", "en": "Mathematics"},
        "physics": {"uz": "Fizika", "en": "Physics"},
        "native": {"uz": "Ona tili", "en": "Native language (Uzbek)"},
        "chemistry": {"uz": "Kimyo", "en": "Chemistry"},
        "biology": {"uz": "Biologiya", "en": "Biology"},
        "history": {"uz": "Tarix", "en": "History"},
    },
    "sat": {
        "math": {"uz": "Matematika", "en": "Math"},
        "rw": {"uz": "Reading & Writing", "en": "Reading & Writing"},
    },
}

TXT = {
    "uz": {
        "choose_lang": "Tilni tanlang / Choose language:",
        "menu": "Asosiy menyu. Nimani xohlaysiz?",
        "b_test": "📝 Daraja aniqlash testi",
        "b_ask": "🤖 Savol berish (bot)",
        "b_results": "📊 Natijalarim",
        "b_lang": "🌐 Tilni o'zgartirish",
        "b_game": "🎮 O'yin",
        "b_back": "⬅️ Menyu",
        "choose_exam": "Qaysi imtihon bo'yicha test topshirasiz?",
        "exam_natcert": "Milliy sertifikat",
        "choose_subject": "Fanni tanlang:",
        "generating": "⏳ Savollar tayyorlanmoqda, biroz kuting...",
        "gen_fail": "❌ Savollarni tayyorlab bo'lmadi. Keyinroq qayta urinib ko'ring.",
        "q": "Savol",
        "right": "✅ To'g'ri!",
        "wrong": "❌ Noto'g'ri. To'g'ri javob:",
        "next": "Keyingisi ➡️",
        "finish": "Natijani ko'rish 🏁",
        "result": "🏁 Test tugadi!",
        "score": "Natija",
        "level": "Daraja",
        "approx": "Eslatma: bu taxminiy baho, rasmiy imtihon natijasi emas.",
        "natcert_note": "ℹ️ Rasmiy sertifikat balli Rash modeli bilan hisoblanadi (savol qiyinligiga bog'liq), shuning uchun bu daraja faqat taxminiy.\nRasmiy darajalar (ball): {official}",
        "b_review": "🔁 Xatolarni ko'rish ({n})",
        "b_share": "📤 Do'stga ulashish",
        "review_title": "🔁 Xato qilingan savol",
        "your_answer": "Sizning javobingiz",
        "correct_answer": "To'g'ri javob",
        "perfect": "🎉 Ajoyib! Hamma javob to'g'ri.",
        "share_text": "Men {name} bo'yicha testda {correct}/{total} natija oldim! Sen ham o'z darajangni sinab ko'r 👇",
        "ask_intro": "Savolingizni yozing. Men faqat o'quv fanlari bo'yicha javob beraman. Menyuga qaytish: /menu",
        "thinking": "⏳ Javob tayyorlanmoqda...",
        "ai_fail": "❌ Xatolik yuz berdi, keyinroq urinib ko'ring.",
        "no_results": "Hali test topshirmagansiz.",
        "results_title": "📊 So'nggi natijalaringiz:",
        "use_menu": "Menyuga qaytish: /menu",
        "test_active": "Test davom etmoqda. Javob variantlaridan birini tanlang.",
        "soon": "🛠 Bu bo'lim tez orada qo'shiladi. Hozircha CEFR testini sinab ko'ring.",
        "ai_off": "🛠 Savol-javob rejimi hozircha o'chirilgan. Tez orada ishga tushadi.",
        "b_lesson": "📚 Darslik",
        "lesson_choose": "Qaysi fandan dars konspekti kerak?",
        "lesson_topic": "📚 {subject}\n\nMavzuni yozing (masalan: Kvadrat tenglamalar). Menyuga qaytish: /menu",
        "lesson_wait": "⏳ Dars tayyorlanmoqda...",
        "lesson_next": "Yana mavzu yozishingiz mumkin yoki menyuga qayting.",
        "b_profile": "👤 Profil",
        "b_edit": "✏️ Tahrirlash",
        "b_share_phone": "📱 Raqamni yuborish",
        "ask_name": "Ro'yxatdan o'tish uchun ismingizni kiriting:",
        "ask_phone": "Endi mobil raqamingizni yuboring. Tugmani bosing yoki +998901234567 ko'rinishida yozing.",
        "bad_name": "Ism 2 tadan 50 tagacha belgidan iborat bo'lishi kerak. Qaytadan kiriting:",
        "bad_phone": "Raqam noto'g'ri. Qaytadan kiriting (masalan: +998901234567) yoki tugmani bosing.",
        "own_contact": "Iltimos, faqat o'zingizning raqamingizni yuboring.",
        "saved": "✅ Profil saqlandi!",
        "profile_title": "👤 Profilingiz",
        "p_name": "Ism",
        "p_phone": "Telefon",
        "p_best": "🏆 Eng yuqori natija",
        "p_cefr": "🎓 Eng yuqori CEFR darajasi",
        "p_none": "Eng yuqori natija: hali test topshirmagansiz.",
    },
    "en": {
        "choose_lang": "Tilni tanlang / Choose language:",
        "menu": "Main menu. What would you like to do?",
        "b_test": "📝 Level test",
        "b_ask": "🤖 Ask a question (bot)",
        "b_results": "📊 My results",
        "b_lang": "🌐 Change language",
        "b_game": "🎮 Game",
        "b_back": "⬅️ Menu",
        "choose_exam": "Which exam do you want to take a test for?",
        "exam_natcert": "National certificate",
        "choose_subject": "Choose a subject:",
        "generating": "⏳ Preparing questions, please wait...",
        "gen_fail": "❌ Could not prepare the questions. Please try again later.",
        "q": "Question",
        "right": "✅ Correct!",
        "wrong": "❌ Wrong. Correct answer:",
        "next": "Next ➡️",
        "finish": "See result 🏁",
        "result": "🏁 Test finished!",
        "score": "Score",
        "level": "Level",
        "approx": "Note: this is an approximate estimate, not an official exam result.",
        "natcert_note": "ℹ️ The official certificate score is computed with the Rasch model (it depends on question difficulty), so this level is only an estimate.\nOfficial levels (score): {official}",
        "b_review": "🔁 Review mistakes ({n})",
        "b_share": "📤 Share with a friend",
        "review_title": "🔁 Question you got wrong",
        "your_answer": "Your answer",
        "correct_answer": "Correct answer",
        "perfect": "🎉 Excellent! All answers are correct.",
        "share_text": "I scored {correct}/{total} on the {name} test! Check your own level too 👇",
        "ask_intro": "Type your question. I only answer academic subjects. Back to menu: /menu",
        "thinking": "⏳ Preparing an answer...",
        "ai_fail": "❌ Something went wrong, please try again later.",
        "no_results": "You haven't taken any test yet.",
        "results_title": "📊 Your latest results:",
        "use_menu": "Back to menu: /menu",
        "test_active": "A test is in progress. Please choose one of the answer options.",
        "soon": "🛠 This section is coming soon. For now, try the CEFR test.",
        "ai_off": "🛠 The Q&A mode is switched off for now. It will be available soon.",
        "b_lesson": "📚 Textbook",
        "lesson_choose": "Which subject do you need a lesson summary for?",
        "lesson_topic": "📚 {subject}\n\nType a topic (e.g. Quadratic equations). Back to menu: /menu",
        "lesson_wait": "⏳ Preparing the lesson...",
        "lesson_next": "You can type another topic or go back to the menu.",
        "b_profile": "👤 Profile",
        "b_edit": "✏️ Edit",
        "b_share_phone": "📱 Share phone number",
        "ask_name": "To register, please enter your name:",
        "ask_phone": "Now send your mobile number. Tap the button or type it like +998901234567.",
        "bad_name": "The name must be 2 to 50 characters long. Please try again:",
        "bad_phone": "Invalid number. Try again (e.g. +998901234567) or tap the button.",
        "own_contact": "Please share your own phone number only.",
        "saved": "✅ Profile saved!",
        "profile_title": "👤 Your profile",
        "p_name": "Name",
        "p_phone": "Phone",
        "p_best": "🏆 Best result",
        "p_cefr": "🎓 Highest CEFR level",
        "p_none": "Best result: you haven't taken any test yet.",
    },
}

LESSON_SUBJECTS = {
    "english": {"uz": "Ingliz tili", "en": "English"},
    "math": {"uz": "Matematika", "en": "Mathematics"},
    "physics": {"uz": "Fizika", "en": "Physics"},
    "native": {"uz": "Ona tili", "en": "Native language (Uzbek)"},
    "chemistry": {"uz": "Kimyo", "en": "Chemistry"},
    "biology": {"uz": "Biologiya", "en": "Biology"},
    "history": {"uz": "Tarix", "en": "History"},
    "sat_math": {"uz": "SAT Matematika", "en": "SAT Math"},
    "sat_rw": {"uz": "SAT Reading & Writing", "en": "SAT Reading & Writing"},
}

LETTERS = "ABCD"
CEFR_ORDER = ["A1", "A2", "B1", "B2", "C1", "C2"]


def t(lang: str, key: str) -> str:
    return TXT[lang][key]


def lang_of(user_id: int) -> str:
    return db.get_lang(user_id) or "uz"


def exam_name(exam: str, lang: str) -> str:
    return EXAMS[exam] or t(lang, "exam_natcert")


def subject_name(exam: str, subject: str, lang: str) -> str:
    if exam in SUBJECTS and subject in SUBJECTS[exam]:
        return SUBJECTS[exam][subject][lang]
    return "English"


def kb_lang():
    b = InlineKeyboardBuilder()
    b.button(text="🇺🇿 O'zbekcha", callback_data="lang:uz")
    b.button(text="🇬🇧 English", callback_data="lang:en")
    b.adjust(2)
    return b.as_markup()


def kb_menu(lang: str):
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "b_test"), callback_data="menu:test")
    b.button(text=t(lang, "b_lesson"), callback_data="menu:lesson")
    b.button(text=t(lang, "b_ask"), callback_data="menu:ask")
    b.button(text=t(lang, "b_results"), callback_data="menu:results")
    b.button(text=t(lang, "b_profile"), callback_data="menu:profile")
    if GAME_URL:
        b.button(text=t(lang, "b_game"), web_app=WebAppInfo(url=GAME_URL))
    b.button(text=t(lang, "b_lang"), callback_data="menu:lang")
    b.adjust(1)
    return b.as_markup()


def kb_back(lang: str):
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "b_back"), callback_data="menu:home")
    return b.as_markup()


# ---------- start / menu ----------


async def start_registration(m: Message, state: FSMContext, lang: str):
    """Ism so'raydi (ro'yxatdan o'tishning 1-qadami)."""
    await state.set_state(S.reg_name)
    await m.answer(t(lang, "ask_name"), reply_markup=ReplyKeyboardRemove())


@dp.message(CommandStart())
async def cmd_start(m: Message, state: FSMContext):
    await state.clear()
    if db.get_lang(m.from_user.id) is None:
        await m.answer(t("uz", "choose_lang"), reply_markup=kb_lang())
        return
    lang = lang_of(m.from_user.id)
    if db.get_profile(m.from_user.id) is None:
        await start_registration(m, state, lang)
    else:
        await m.answer(t(lang, "menu"), reply_markup=kb_menu(lang))


@dp.message(Command("menu"))
async def cmd_menu(m: Message, state: FSMContext):
    await state.clear()
    lang = lang_of(m.from_user.id)
    if db.get_profile(m.from_user.id) is None:
        await start_registration(m, state, lang)
    else:
        await m.answer(t(lang, "menu"), reply_markup=kb_menu(lang))


@dp.callback_query(F.data.startswith("lang:"))
async def cb_lang(cb: CallbackQuery, state: FSMContext):
    lang = cb.data.split(":")[1]
    db.set_lang(cb.from_user.id, lang)
    await state.clear()
    if db.get_profile(cb.from_user.id) is None:
        await cb.message.edit_text(t(lang, "ask_name"))
        await state.set_state(S.reg_name)
    else:
        await cb.message.edit_text(t(lang, "menu"), reply_markup=kb_menu(lang))
    await cb.answer()


# ---------- profil ----------


def normalize_phone(raw: str):
    """+998 90 123-45-67 -> +998901234567. Noto'g'ri bo'lsa None."""
    cleaned = "".join(ch for ch in raw if ch.isdigit() or ch == "+")
    digits = cleaned.lstrip("+")
    if not digits.isdigit() or not 9 <= len(digits) <= 15:
        return None
    # 9 xonali mahalliy raqam (90 123 45 67) bo'lsa, O'zbekiston kodini qo'shamiz
    if len(digits) == 9:
        digits = "998" + digits
    return "+" + digits


@dp.message(S.reg_name, F.text)
async def reg_name(m: Message, state: FSMContext):
    lang = lang_of(m.from_user.id)
    name = " ".join(m.text.split())
    if not 2 <= len(name) <= 50 or name.startswith("/"):
        await m.answer(t(lang, "bad_name"))
        return
    await state.update_data(name=name)
    await state.set_state(S.reg_phone)
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "b_share_phone"), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await m.answer(t(lang, "ask_phone"), reply_markup=kb)


@dp.message(S.reg_phone)
async def reg_phone(m: Message, state: FSMContext):
    lang = lang_of(m.from_user.id)
    if m.contact:
        # Boshqa odamning kontaktini qabul qilmaymiz
        if m.contact.user_id != m.from_user.id:
            await m.answer(t(lang, "own_contact"))
            return
        phone = normalize_phone(m.contact.phone_number)
    elif m.text:
        phone = normalize_phone(m.text)
    else:
        phone = None
    if phone is None:
        await m.answer(t(lang, "bad_phone"))
        return
    data = await state.get_data()
    db.save_profile(m.from_user.id, data["name"], phone)
    await state.clear()
    await m.answer(t(lang, "saved"), reply_markup=ReplyKeyboardRemove())
    await m.answer(t(lang, "menu"), reply_markup=kb_menu(lang))


@dp.callback_query(F.data == "menu:profile")
async def cb_profile(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    uid = cb.from_user.id
    profile = db.get_profile(uid)
    if profile is None:
        await cb.answer()
        await cb.message.edit_text(t(lang, "ask_name"))
        await state.set_state(S.reg_name)
        return
    name, phone = profile
    lines = [
        t(lang, "profile_title"),
        "",
        f"{t(lang, 'p_name')}: {name}",
        f"{t(lang, 'p_phone')}: {phone}",
        "",
    ]
    best = db.best_result(uid)
    if best:
        exam, subject, correct, total, level = best
        label = exam_name(exam, lang)
        if exam in SUBJECTS:
            label += f" / {subject_name(exam, subject, lang)}"
        pct = round(100 * correct / total)
        lines.append(f"{t(lang, 'p_best')}: {label}")
        lines.append(f"{correct}/{total} ({pct}%), {level}")
        cefr = db.best_cefr(uid)
        if cefr:
            lines.append(f"{t(lang, 'p_cefr')}: {cefr}")
    else:
        lines.append(t(lang, "p_none"))
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "b_edit"), callback_data="profile:edit")
    b.button(text=t(lang, "b_back"), callback_data="menu:home")
    b.adjust(1)
    await cb.message.edit_text("\n".join(lines), reply_markup=b.as_markup())
    await cb.answer()


@dp.callback_query(F.data == "profile:edit")
async def cb_profile_edit(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    await state.set_state(S.reg_name)
    await cb.message.edit_text(t(lang, "ask_name"))
    await cb.answer()


@dp.callback_query(F.data == "menu:home")
async def cb_home(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    lang = lang_of(cb.from_user.id)
    await cb.message.edit_text(t(lang, "menu"), reply_markup=kb_menu(lang))
    await cb.answer()


@dp.callback_query(F.data == "menu:lang")
async def cb_change_lang(cb: CallbackQuery):
    await cb.message.edit_text(t("uz", "choose_lang"), reply_markup=kb_lang())
    await cb.answer()


@dp.callback_query(F.data == "menu:results")
async def cb_results(cb: CallbackQuery):
    lang = lang_of(cb.from_user.id)
    rows = db.last_results(cb.from_user.id)
    if not rows:
        text = t(lang, "no_results")
    else:
        lines = [t(lang, "results_title"), ""]
        for exam, subject, correct, total, level, created in rows:
            name = exam_name(exam, lang)
            if exam in SUBJECTS:
                name += f" / {subject_name(exam, subject, lang)}"
            lines.append(f"• {name}: {correct}/{total}, {level} ({created[:10]})")
        text = "\n".join(lines)
    await cb.message.edit_text(text, reply_markup=kb_back(lang))
    await cb.answer()


# ---------- test flow ----------


@dp.callback_query(F.data == "menu:test")
async def cb_test(cb: CallbackQuery):
    lang = lang_of(cb.from_user.id)
    b = InlineKeyboardBuilder()
    for key in EXAMS:
        b.button(text=exam_name(key, lang), callback_data=f"exam:{key}")
    b.button(text=t(lang, "b_back"), callback_data="menu:home")
    b.adjust(2, 2, 1)
    await cb.message.edit_text(t(lang, "choose_exam"), reply_markup=b.as_markup())
    await cb.answer()


@dp.callback_query(F.data.startswith("exam:"))
async def cb_exam(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    exam = cb.data.split(":")[1]
    if exam in SUBJECTS:
        b = InlineKeyboardBuilder()
        for key, names in SUBJECTS[exam].items():
            b.button(text=names[lang], callback_data=f"subj:{exam}:{key}")
        b.button(text=t(lang, "b_back"), callback_data="menu:test")
        b.adjust(2)
        await cb.message.edit_text(
            t(lang, "choose_subject"), reply_markup=b.as_markup()
        )
        await cb.answer()
    else:
        await begin_test(cb, state, exam, "english")


@dp.callback_query(F.data.startswith("subj:"))
async def cb_subject(cb: CallbackQuery, state: FSMContext):
    _, exam, subject = cb.data.split(":")
    await begin_test(cb, state, exam, subject)


async def begin_test(cb: CallbackQuery, state: FSMContext, exam: str, subject: str):
    lang = lang_of(cb.from_user.id)
    await cb.answer()
    if bank.has_bank(exam, subject):
        questions = bank.load_questions(exam, subject, count=20)
    elif AI_ENABLED:
        await cb.message.edit_text(t(lang, "generating"))
        try:
            questions = await ai.generate_questions(exam, subject, lang)
        except Exception:
            logging.exception("Savol yaratishda xato")
            await cb.message.edit_text(
                t(lang, "gen_fail"), reply_markup=kb_back(lang)
            )
            return
    else:
        await cb.message.edit_text(t(lang, "soon"), reply_markup=kb_back(lang))
        return
    await state.set_state(S.testing)
    await state.update_data(
        exam=exam, subject=subject, questions=questions, idx=0, correct=0, levels={}
    )
    await send_question(cb.message, state, lang)


async def send_question(msg: Message, state: FSMContext, lang: str):
    data = await state.get_data()
    i, qs = data["idx"], data["questions"]
    q = qs[i]
    body = f"{t(lang, 'q')} {i + 1}/{len(qs)}\n\n{q['q']}\n\n"
    body += "\n".join(f"{LETTERS[k]}) {o}" for k, o in enumerate(q["options"]))
    b = InlineKeyboardBuilder()
    for k in range(4):
        b.button(text=LETTERS[k], callback_data=f"ans:{k}")
    b.adjust(4)
    await msg.edit_text(body, reply_markup=b.as_markup())


@dp.callback_query(S.testing, F.data.startswith("ans:"))
async def cb_answer(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    data = await state.get_data()
    i, qs = data["idx"], data["questions"]
    q = qs[i]
    chosen = int(cb.data.split(":")[1])
    ok = chosen == q["answer"]
    correct = data["correct"] + (1 if ok else 0)
    levels = data["levels"]
    if ok and q["level"]:
        levels[q["level"]] = levels.get(q["level"], 0) + 1
    wrong = data.get("wrong", [])
    if not ok:
        wrong.append(
            {
                "q": q["q"],
                "options": q["options"],
                "answer": q["answer"],
                "chosen": chosen,
                "explanation": q["explanation"],
            }
        )
    await state.update_data(correct=correct, levels=levels, wrong=wrong)

    head = t(lang, "right") if ok else (
        f"{t(lang, 'wrong')} {LETTERS[q['answer']]}) {q['options'][q['answer']]}"
    )
    text = f"{t(lang, 'q')} {i + 1}/{len(qs)}\n\n{q['q']}\n\n{head}"
    expl = q["explanation"]
    if isinstance(expl, dict):
        expl = expl.get(lang) or expl.get("en", "")
    if expl:
        text += f"\n\n💡 {expl}"
    last = i + 1 >= len(qs)
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "finish" if last else "next"), callback_data="next")
    await cb.message.edit_text(text, reply_markup=b.as_markup())
    await cb.answer()


@dp.callback_query(S.testing, F.data == "next")
async def cb_next(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    data = await state.get_data()
    idx = data["idx"] + 1
    if idx < len(data["questions"]):
        await state.update_data(idx=idx)
        await send_question(cb.message, state, lang)
    else:
        await finish_test(cb, state, lang, data)
    await cb.answer()


def estimate_level(
    exam: str, correct: int, total: int, levels: dict, questions: list
) -> str:
    pct = round(100 * correct / total)
    if exam == "cefr":
        per_level_total = {}
        for q in questions:
            per_level_total[q["level"]] = per_level_total.get(q["level"], 0) + 1
        level = "Pre-A1"
        for lv in CEFR_ORDER:
            tot = per_level_total.get(lv, 0)
            # daraja o'tilgan hisoblanadi: shu darajadagi savollarning kamida yarmi to'g'ri
            if tot and levels.get(lv, 0) * 2 >= tot:
                level = lv
            else:
                break
        return level
    if exam == "toefl":
        return f"~{round(pct * 1.2)}/120"
    if exam == "sat":
        return f"~{200 + round(pct * 6)}/800"
    if exam == "natcert":
        for min_pct, lv in NATCERT_PCT_LEVELS:
            if pct >= min_pct:
                return f"~{lv}"
        return "<C"
    return f"{pct}%"


async def finish_test(cb: CallbackQuery, state: FSMContext, lang: str, data: dict):
    exam, subject = data["exam"], data["subject"]
    total, correct = len(data["questions"]), data["correct"]
    level = estimate_level(exam, correct, total, data["levels"], data["questions"])
    db.save_result(cb.from_user.id, exam, subject, correct, total, level)
    wrong = data.get("wrong", [])
    # Xatolarni ko'rib chiqish uchun ma'lumotni saqlab qolamiz (holat: review)
    await state.clear()
    await state.set_state(S.review)
    await state.update_data(wrong=wrong, ridx=0)
    name = exam_name(exam, lang)
    if exam in SUBJECTS:
        name += f" / {subject_name(exam, subject, lang)}"
    text = (
        f"{t(lang, 'result')}\n\n{name}\n"
        f"{t(lang, 'score')}: {correct}/{total}\n"
        f"{t(lang, 'level')}: {level}\n\n{t(lang, 'approx')}"
    )
    if exam == "natcert":
        text += "\n\n" + t(lang, "natcert_note").format(official=NATCERT_OFFICIAL)
    if not wrong:
        text += f"\n\n{t(lang, 'perfect')}"
    b = InlineKeyboardBuilder()
    if wrong:
        b.button(
            text=t(lang, "b_review").format(n=len(wrong)), callback_data="rev:start"
        )
    if BOT_USERNAME:
        share = t(lang, "share_text").format(
            name=name, correct=correct, total=total
        )
        b.button(
            text=t(lang, "b_share"),
            url=f"https://t.me/share/url?url={quote('https://t.me/' + BOT_USERNAME)}"
            f"&text={quote(share)}",
        )
    b.button(text=t(lang, "b_back"), callback_data="menu:home")
    b.adjust(1)
    await cb.message.edit_text(text, reply_markup=b.as_markup())


def review_text(lang: str, item: dict, pos: int, total: int) -> str:
    opts = item["options"]
    return (
        f"{t(lang, 'review_title')} {pos}/{total}\n\n{item['q']}\n\n"
        f"❌ {t(lang, 'your_answer')}: {LETTERS[item['chosen']]}) {opts[item['chosen']]}\n"
        f"✅ {t(lang, 'correct_answer')}: {LETTERS[item['answer']]}) {opts[item['answer']]}"
        + (
            f"\n\n💡 {item['explanation'].get(lang) or item['explanation'].get('en', '')}"
            if isinstance(item["explanation"], dict) and item["explanation"]
            else (f"\n\n💡 {item['explanation']}" if item["explanation"] else "")
        )
    )


@dp.callback_query(S.review, F.data.in_({"rev:start", "rev:next"}))
async def cb_review(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    data = await state.get_data()
    wrong, i = data.get("wrong", []), data.get("ridx", 0)
    if i >= len(wrong):
        await cb.answer()
        return
    await state.update_data(ridx=i + 1)
    b = InlineKeyboardBuilder()
    if i + 1 < len(wrong):
        b.button(text=t(lang, "next"), callback_data="rev:next")
    b.button(text=t(lang, "b_back"), callback_data="menu:home")
    b.adjust(1)
    text = review_text(lang, wrong[i], i + 1, len(wrong))[:4000]
    if cb.data == "rev:start":
        # Natija xabari joyida qoladi, xatolar yangi xabarda chiqadi
        await cb.message.answer(text, reply_markup=b.as_markup())
    else:
        await cb.message.edit_text(text, reply_markup=b.as_markup())
    await cb.answer()


@dp.message(S.testing)
async def msg_during_test(m: Message):
    await m.answer(t(lang_of(m.from_user.id), "test_active"))


# ---------- tutor (Claude) ----------


@dp.callback_query(F.data == "menu:ask")
async def cb_ask(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    if not AI_ENABLED:
        await cb.message.edit_text(t(lang, "ai_off"), reply_markup=kb_back(lang))
        await cb.answer()
        return
    await state.set_state(S.tutor)
    await state.update_data(history=[])
    await cb.message.edit_text(t(lang, "ask_intro"), reply_markup=kb_back(lang))
    await cb.answer()


@dp.message(S.tutor, F.text)
async def msg_tutor(m: Message, state: FSMContext):
    lang = lang_of(m.from_user.id)
    data = await state.get_data()
    history = data.get("history", [])
    wait = await m.answer(t(lang, "thinking"))
    try:
        answer = await ai.ask_tutor(m.text[:2000], lang, history)
    except Exception:
        logging.exception("Claude xatosi")
        await wait.edit_text(t(lang, "ai_fail"))
        return
    history += [
        {"role": "user", "content": m.text[:2000]},
        {"role": "assistant", "content": answer},
    ]
    await state.update_data(history=history[-8:])
    await wait.edit_text(answer[:4000])


# ---------- darslik (Claude dars konspekti) ----------


@dp.callback_query(F.data == "menu:lesson")
async def cb_lesson(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    if not AI_ENABLED:
        await cb.message.edit_text(t(lang, "ai_off"), reply_markup=kb_back(lang))
        await cb.answer()
        return
    await state.clear()
    b = InlineKeyboardBuilder()
    for key, names in LESSON_SUBJECTS.items():
        b.button(text=names[lang], callback_data=f"lsub:{key}")
    b.button(text=t(lang, "b_back"), callback_data="menu:home")
    b.adjust(2)
    await cb.message.edit_text(t(lang, "lesson_choose"), reply_markup=b.as_markup())
    await cb.answer()


@dp.callback_query(F.data.startswith("lsub:"))
async def cb_lesson_subject(cb: CallbackQuery, state: FSMContext):
    lang = lang_of(cb.from_user.id)
    key = cb.data.split(":")[1]
    if key not in LESSON_SUBJECTS:
        await cb.answer()
        return
    await state.set_state(S.lesson)
    await state.update_data(lesson_subject=key)
    await cb.message.edit_text(
        t(lang, "lesson_topic").format(subject=LESSON_SUBJECTS[key][lang]),
        reply_markup=kb_back(lang),
    )
    await cb.answer()


@dp.message(S.lesson, F.text)
async def msg_lesson(m: Message, state: FSMContext):
    lang = lang_of(m.from_user.id)
    data = await state.get_data()
    key = data.get("lesson_subject", "english")
    wait = await m.answer(t(lang, "lesson_wait"))
    try:
        text = await ai.generate_lesson(
            LESSON_SUBJECTS[key]["en"], m.text[:200], lang
        )
    except Exception:
        logging.exception("Dars yaratishda xato")
        await wait.edit_text(t(lang, "ai_fail"))
        return
    await wait.edit_text(text[:4000])
    await m.answer(t(lang, "lesson_next"), reply_markup=kb_back(lang))


@dp.callback_query()
async def stale_callback(cb: CallbackQuery):
    """Eskirgan tugma (masalan, bot qayta ishga tushgandan keyin) bosilsa."""
    await cb.answer("Menyuga qaytish: /menu", show_alert=True)


@dp.message()
async def fallback(m: Message, state: FSMContext):
    lang = lang_of(m.from_user.id)
    if db.get_profile(m.from_user.id) is None:
        await start_registration(m, state, lang)
        return
    await m.answer(t(lang, "use_menu"))


async def main():
    global BOT_USERNAME
    db.init_db()
    bot = Bot(BOT_TOKEN)
    BOT_USERNAME = (await bot.get_me()).username or ""
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())