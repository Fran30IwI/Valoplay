"""Aim trainer: 30 segundos de objetivos que aparecen y hay que disparar.

El cliente juega y envía los datos crudos (tiempo de reacción de cada acierto,
clics errados, objetivos vencidos). El puntaje lo calcula el servidor, que además
rechaza resultados imposibles para la dificultad elegida.
"""
from ..errors import AppError

DURATION_MS = 30_000
MIN_REACTION_MS = 80          # nadie reacciona en menos que esto
HIT_POINTS = 100
SPEED_BONUS = 100             # extra por acertar rápido (lineal con la vida del objetivo)
MISS_PENALTY = 25

DIFFICULTIES = {
    "facil":   {"label": "Fácil",   "radius": 42, "life_ms": 1800, "interval_ms": 900},
    "normal":  {"label": "Normal",  "radius": 32, "life_ms": 1300, "interval_ms": 700},
    "dificil": {"label": "Difícil", "radius": 22, "life_ms": 900,  "interval_ms": 500},
}


def config():
    return {"duration_ms": DURATION_MS, "difficulties": DIFFICULTIES,
            "hit_points": HIT_POINTS, "speed_bonus": SPEED_BONUS, "miss_penalty": MISS_PENALTY}


def calc_score(reactions, misses, life_ms):
    """100 por acierto + hasta 100 por rapidez − 25 por clic errado (mínimo 0)."""
    points = sum(HIT_POINTS + round(SPEED_BONUS * max(0.0, (life_ms - r) / life_ms)) for r in reactions)
    return max(0, points - MISS_PENALTY * misses)


def _int(value, name, lo=0, hi=10_000):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise AppError(f"Dato inválido: {name}")
    return value


def submit(conn, nickname, difficulty, reactions, misses, expired):
    cfg = DIFFICULTIES.get(difficulty)
    if not cfg:
        raise AppError("Dificultad inválida")
    if not isinstance(reactions, list):
        raise AppError("Dato inválido: reactions")
    reactions = [_int(r, "reaction", 0, cfg["life_ms"]) for r in reactions]
    misses, expired = _int(misses, "misses"), _int(expired, "expired")
    max_targets = DURATION_MS // cfg["interval_ms"] + 2
    if len(reactions) + expired > max_targets:
        raise AppError("Resultado imposible para esta dificultad")
    if any(r < MIN_REACTION_MS for r in reactions):
        raise AppError("Resultado imposible: reacciones demasiado rápidas")

    hits = len(reactions)
    shots = hits + misses
    score = calc_score(reactions, misses, cfg["life_ms"])
    accuracy = round(hits / shots, 3) if shots else 0.0
    avg = round(sum(reactions) / hits) if hits else 0
    nick = (nickname or "").strip()[:20] or "Anónimo"
    cur = conn.execute(
        "INSERT INTO aim_scores (nickname, difficulty, score, hits, misses, expired, accuracy, avg_reaction)"
        " VALUES (?,?,?,?,?,?,?,?)", (nick, difficulty, score, hits, misses, expired, accuracy, avg))
    conn.commit()
    position = conn.execute("SELECT COUNT(*) FROM aim_scores WHERE difficulty = ? AND score > ?",
                            (difficulty, score)).fetchone()[0] + 1
    return {"id": cur.lastrowid, "nickname": nick, "difficulty": difficulty, "score": score, "hits": hits,
            "misses": misses, "expired": expired, "accuracy": accuracy, "avg_reaction": avg, "position": position}


def ranking(conn, difficulty, limit=10):
    if difficulty not in DIFFICULTIES:
        raise AppError("Dificultad inválida")
    rows = conn.execute(
        "SELECT nickname, score, hits, misses, accuracy, avg_reaction, created_at FROM aim_scores"
        " WHERE difficulty = ? AND hits > 0 ORDER BY score DESC, created_at ASC LIMIT ?", (difficulty, limit))
    return [dict(r) for r in rows]
