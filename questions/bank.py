"""Tayyor savollar bazasi: questions/ papkasidagi JSON fayllar.

Fayl nomi:  cefr.json, toefl.json, sat_math.json, sat_rw.json,
            natcert_math.json, natcert_physics.json va hokazo.
"""
import json
import random
from pathlib import Path

DIR = Path(__file__).parent / "questions"


def _file_for(exam: str, subject: str) -> Path:
    if exam in ("cefr", "toefl"):
        return DIR / f"{exam}.json"
    return DIR / f"{exam}_{subject}.json"


def has_bank(exam: str, subject: str) -> bool:
    return _file_for(exam, subject).exists()


def load_questions(exam: str, subject: str, count: int = 15):
    """Savollarni o'qiydi. CEFR uchun tartib saqlanadi (A1 dan C2 gacha),
    boshqalar uchun aralashtiriladi va 'count' tasi olinadi."""
    data = json.loads(_file_for(exam, subject).read_text(encoding="utf-8"))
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

