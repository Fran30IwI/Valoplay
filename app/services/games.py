"""Juegos de adivinar: agente, habilidad, arma y skin.

La respuesta correcta vive solo en el servidor; al cliente se le entregan
pistas progresivas a medida que falla.
"""
import json
import random
import re
import unicodedata
import uuid

from ..errors import AppError, NotFound
from .catalog import Catalog

MODES = ("agente", "habilidad", "arma", "skin")
MAX_ATTEMPTS = 5


def normalize(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", text.lower())


def calc_score(attempts_before_win):
    """100 puntos al primer intento; -20 por cada fallo."""
    return max(20, 100 - 20 * attempts_before_win)


def censor(text, name):
    return re.sub(re.escape(name), "█" * len(name), text or "", flags=re.IGNORECASE)


def _hints_agente(cat, answer_id):
    a = cat.agent(answer_id)
    return a.name, {}, [
        {"type": "image", "label": "Silueta", "value": a.portrait, "silhouette": True},
        {"type": "text", "label": "Rol", "value": a.role},
        {"type": "images", "label": "Habilidades", "value": [x.icon for x in a.abilities]},
        {"type": "text", "label": "Año de lanzamiento", "value": str(a.release_year)},
        {"type": "text", "label": "Descripción", "value": censor(a.description, a.name)},
    ]


def _hints_habilidad(cat, answer_id):
    ab = next(x for x in cat.abilities() if x.id == answer_id)
    agent = cat.agent(ab.agent_uuid)
    return ab.name, {}, [
        {"type": "image", "label": "Ícono", "value": ab.icon, "silhouette": True},
        {"type": "text", "label": "Tecla", "value": ab.slot},
        {"type": "text", "label": "Rol del agente", "value": agent.role},
        {"type": "text", "label": "Inicial del agente", "value": agent.name[0]},
        {"type": "text", "label": "Descripción", "value": censor(ab.description, ab.name)},
    ]


def _hints_arma(cat, answer_id):
    w = cat.weapon(answer_id)
    skins = cat.skins(w.uuid)
    skin = skins[len(skins) // 2] if skins else None  # determinista: la pista no cambia entre consultas
    hints = [
        {"type": "image", "label": "Silueta", "value": w.killfeed_icon or w.icon, "silhouette": True},
        {"type": "text", "label": "Categoría", "value": w.category},
        {"type": "text", "label": "Costo", "value": f"{w.cost} créditos" if w.cost else "Gratis"},
        {"type": "text", "label": "Letras", "value": str(len(w.name))},
    ]
    if skin:
        hints.append({"type": "image", "label": "Una de sus skins", "value": skin.image})
    return w.name, {}, hints


def _hints_skin(cat, answer_id):
    s = cat.skin(answer_id)
    w = cat.weapon(s.weapon_uuid)
    return s.name, {}, [
        {"type": "image", "label": "Skin", "value": s.image},
        {"type": "text", "label": "Categoría del arma", "value": w.category},
        {"type": "text", "label": "Arma", "value": w.name},
        {"type": "text", "label": "Letras del nombre", "value": str(len(s.name))},
        {"type": "text", "label": "Primera palabra", "value": s.name.split()[0]},
    ]


BUILDERS = {"agente": _hints_agente, "habilidad": _hints_habilidad,
            "arma": _hints_arma, "skin": _hints_skin}


def _pick_answer(cat, mode):
    if mode == "agente":
        return random.choice(cat.agents()).uuid
    if mode == "habilidad":
        return random.choice(cat.abilities()).id
    if mode == "arma":
        return random.choice(cat.weapons()).uuid
    return random.choice(cat.skins()).uuid


def options(conn, mode):
    """Nombres válidos para el autocompletado del campo de respuesta."""
    cat = Catalog(conn)
    if mode == "agente":
        names = [a.name for a in cat.agents()]
    elif mode == "habilidad":
        names = sorted({a.name for a in cat.abilities()})
    elif mode == "arma":
        names = [w.name for w in cat.weapons()]
    elif mode == "skin":
        names = sorted({s.name for s in cat.skins()})
    else:
        raise AppError("Modo inválido")
    return names


def start(conn, mode, nickname=None):
    if mode not in MODES:
        raise AppError("Modo inválido")
    cat = Catalog(conn)
    answer_id = _pick_answer(cat, mode)
    answer, _extra, _hints = BUILDERS[mode](cat, answer_id)
    game_id = uuid.uuid4().hex[:12]
    extra = {"answer_id": answer_id, "nickname": (nickname or "").strip()[:20]}
    conn.execute(
        "INSERT INTO game_sessions (id, mode, answer, extra, max_attempts) VALUES (?,?,?,?,?)",
        (game_id, mode, answer, json.dumps(extra), MAX_ATTEMPTS))
    conn.commit()
    return state(conn, game_id)


def _load(conn, game_id):
    row = conn.execute("SELECT * FROM game_sessions WHERE id = ?", (game_id,)).fetchone()
    if not row:
        raise NotFound("Partida inexistente")
    return row


def state(conn, game_id):
    row = _load(conn, game_id)
    cat = Catalog(conn)
    extra = json.loads(row["extra"])
    _answer, _e, hints = BUILDERS[row["mode"]](cat, extra["answer_id"])
    visible = hints[: row["attempts"] + 1] if row["status"] == "playing" else hints
    result = {
        "id": row["id"], "mode": row["mode"], "status": row["status"],
        "attempts": row["attempts"], "max_attempts": row["max_attempts"],
        "score": row["score"], "hints": visible,
        "hint_total": len(hints),
    }
    if row["status"] != "playing":
        result["answer"] = row["answer"]
        result["reveal"] = hints[0]["value"] if hints else None
    return result


def guess(conn, game_id, text):
    row = _load(conn, game_id)
    if row["status"] != "playing":
        raise AppError("La partida ya terminó")
    if not (text or "").strip():
        raise AppError("Escribí una respuesta")
    correct = normalize(text) == normalize(row["answer"])
    attempts = row["attempts"]
    if correct:
        score = calc_score(attempts)
        conn.execute("UPDATE game_sessions SET status='won', score=?, attempts=? WHERE id=?",
                     (score, attempts + 1, game_id))
    else:
        attempts += 1
        status = "lost" if attempts >= row["max_attempts"] else "playing"
        conn.execute("UPDATE game_sessions SET attempts=?, status=? WHERE id=?",
                     (attempts, status, game_id))
    conn.commit()
    st = state(conn, game_id)
    st["correct"] = correct
    if st["status"] != "playing":
        _save_score(conn, game_id)
    return st


def give_up(conn, game_id):
    row = _load(conn, game_id)
    if row["status"] == "playing":
        conn.execute("UPDATE game_sessions SET status='lost', attempts=max_attempts WHERE id=?", (game_id,))
        conn.commit()
        _save_score(conn, game_id)
    return state(conn, game_id)


def _save_score(conn, game_id):
    row = _load(conn, game_id)
    nick = json.loads(row["extra"]).get("nickname") or "Anónimo"
    conn.execute(
        "INSERT OR IGNORE INTO scores (game_id, nickname, mode, points, won, attempts) VALUES (?,?,?,?,?,?)",
        (game_id, nick, row["mode"], row["score"], 1 if row["status"] == "won" else 0, row["attempts"]))
    conn.commit()


def ranking(conn, mode=None, limit=10):
    sql, args = "SELECT nickname, mode, points, attempts, created_at FROM scores WHERE won = 1", []
    if mode:
        sql += " AND mode = ?"
        args.append(mode)
    sql += " ORDER BY points DESC, created_at ASC LIMIT ?"
    args.append(limit)
    return [dict(r) for r in conn.execute(sql, args)]
