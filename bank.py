"""Tayyor savollar bazasi: questions/ papkasidagi JSON fayllar.

Tuzilma (papkalarni o'zingiz yaratasiz, kod nomlarga qarab topadi):

    questions/
        cefr/               -> ichida CEFR savollari (bitta JSON fayl)
        toefl/              -> ichida TOEFL savollari (bitta JSON fayl)
        sat/                -> ichida SAT fanlari: matematika, reading & writing
        milliy sertifikat/  -> ichida barcha fanlar (alohida fan papkalarisiz)

Papka nomi imtihonni, fayl nomi esa fanni bildiradi (masalan math.json,
matematika.json yoki natcert_math.json: hammasi ishlaydi). Bo'sh joy, _ va -
hisobga olinmaydi, katta-kichik harf farq qilmaydi.
Eski tekis tuzilma (questions/cefr.json, questions/natcert_math.json) ham ishlaydi.
"""
import json
import random
import re
from pathlib import Path

DIR = Path(__file__).parent / "questions"

# Imtihon -> papka nomi bo'lishi mumkin bo'lgan variantlar (normallashtirilgan)
EXAM_DIRS = {
    "cefr": ["cefr"],
    "toefl": ["toefl"],
    "sat": ["sat"],
    "natcert": [
        "natcert", "milliysertifikat", "milliysertifikatlar", "sertifikat",
        "nationalcertificate", "milliy",
    ],
}

# Fan -> fayl nomida uchrashi mumkin bo'lgan so'zlar (normallashtirilgan)
SUBJECT_ALIASES = {
    "english": ["english", "ingliz"],
    "math": ["math", "matematika"],
    "physics": ["physics", "fizika"],
    "native": ["native", "onatili", "uzbek"],
    "chemistry": ["chemistry", "kimyo"],
    "biology": ["biology", "biologiya"],
    "history": ["history", "tarix"],
    "rw": ["rw", "readingwriting", "readingandwriting", "reading"],
}


def _norm(s: str) -> str:
    """'Milliy Sertifikat' / 'milliy_sertifikat' -> 'milliysertifikat'."""
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _exam_folder(exam: str):
    if not DIR.is_dir():
        return None
    wanted = set(EXAM_DIRS.get(exam, [exam]))
    for p in sorted(DIR.iterdir()):
        if p.is_dir() and _norm(p.name) in wanted:
            return p
    return None


def _file_for(exam: str, subject: str):
    folder = _exam_folder(exam)
    if folder is not None:
        files = sorted(folder.glob("*.json"))
        if exam in ("cefr", "toefl"):
            # papkada bitta fayl bo'ladi; "cefr"/"toefl" nomlisi bo'lsa, o'shani olamiz
            for f in files:
                if exam in _norm(f.stem):
                    return f
            if files:
                return files[0]
        else:
            aliases = SUBJECT_ALIASES.get(subject, [subject])
            for f in files:
                stem = _norm(f.stem)
                if any(a in stem for a in aliases):
                    return f
    # Eski tekis tuzilma (zaxira variant)
    if exam in ("cefr", "toefl"):
        return DIR / f"{exam}.json"
    return DIR / f"{exam}_{subject}.json"


def _read(exam: str, subject: str):
    path = _file_for(exam, subject)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, list) and data else None


def has_bank(exam: str, subject: str) -> bool:
    """Fayl bor, bo'sh emas va to'g'ri JSON bo'lsagina True."""
    return _read(exam, subject) is not None


def load_questions(exam: str, subject: str, count: int = 15):
    """Savollarni o'qiydi. CEFR uchun tartib saqlanadi (A1 dan C2 gacha),
    boshqalar uchun aralashtiriladi va 'count' tasi olinadi."""
    data = _read(exam, subject) or []
    if exam != "cefr":
        random.shuffle(data)
        data = data[:count]
    result = []
    for item in data:
        options = list(item["options"])
        answer = item["answer"]
        # Variantlarni aralashtiramiz, to'g'ri javob o'rnini kuzatamiz
        order = list(range(len(options)))
        random.shuffle(order)
        result.append(
            {
                "q": item["q"],
                "options": [options[i] for i in order],
                "answer": order.index(answer),
                "explanation": item.get("explanation", ""),
                "level": item.get("level", ""),
            }
        )
    return result
