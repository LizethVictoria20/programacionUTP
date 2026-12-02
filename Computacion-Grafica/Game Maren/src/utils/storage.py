"""Persistencia de puntajes en JSON (data/puntajes.json)."""
import json
import os
import time
from settings import DATA_DIR

PATH = os.path.join(DATA_DIR, "puntajes.json")


def load_scores():
    try:
        with open(PATH, encoding="utf-8") as f:
            data = json.load(f)
        return sorted(data, key=lambda s: -s["puntaje"])[:10]
    except (OSError, ValueError, KeyError):
        return []


def add_score(nombre, puntaje, tiempo, victoria):
    scores = load_scores()
    scores.append({"nombre": nombre or "Anónimo", "puntaje": int(puntaje),
                   "tiempo": int(tiempo), "victoria": bool(victoria),
                   "fecha": time.strftime("%Y-%m-%d")})
    scores.sort(key=lambda s: -s["puntaje"])
    scores = scores[:10]
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(scores, f, ensure_ascii=False, indent=2)
    except OSError:
        pass
    return scores
