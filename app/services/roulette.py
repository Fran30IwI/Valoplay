"""Ruleta de agentes y desafíos."""
import json
import random

from ..errors import AppError
from .catalog import Catalog

MAX_PLAYERS = 10


def list_challenges(conn):
    return [dict(r) for r in conn.execute("SELECT id, text, is_custom FROM challenges ORDER BY id")]


def add_challenge(conn, text):
    text = (text or "").strip()
    if not 3 <= len(text) <= 120:
        raise AppError("El desafío debe tener entre 3 y 120 caracteres")
    try:
        cur = conn.execute("INSERT INTO challenges (text, is_custom) VALUES (?, 1)", (text,))
    except Exception:
        raise AppError("Ese desafío ya existe", 409)
    conn.commit()
    return {"id": cur.lastrowid, "text": text, "is_custom": 1}


def delete_challenge(conn, challenge_id):
    cur = conn.execute("DELETE FROM challenges WHERE id = ? AND is_custom = 1", (challenge_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise AppError("Solo se pueden borrar desafíos propios", 404)


def spin(conn, players, role=None, unique=True, with_challenge=True):
    """Asigna agente (y desafío) a cada jugador.

    Cada jugador es {"name": str, "role": str|None, "agent": uuid|None}.
    El agente se sortea dentro del rol del jugador (o el rol general `role`
    si el jugador no tiene uno). Si `agent` viene informado se respeta.
    """
    if not players or len(players) > MAX_PLAYERS:
        raise AppError(f"Indicá entre 1 y {MAX_PLAYERS} jugadores")
    cat = Catalog(conn)
    used = {p.get("agent") for p in players if p.get("agent")}

    challenges = [c["text"] for c in list_challenges(conn)] if with_challenge else []
    results = []
    for i, p in enumerate(players):
        name = (p.get("name") or f"Jugador {i + 1}").strip()[:20]
        if p.get("agent"):
            agent = cat.agent(p["agent"])
        else:
            pool = cat.agents(role=p.get("role") or role or None)
            if not pool:
                raise AppError("No hay agentes disponibles con ese rol")
            free = [a for a in pool if a.uuid not in used] if unique else pool
            agent = random.choice(free or pool)
            used.add(agent.uuid)
        results.append({"name": name, "agent": agent.summary(),
                        "challenge": random.choice(challenges) if challenges else None})
    conn.execute("INSERT INTO roulette_spins (result) VALUES (?)", (json.dumps(results),))
    conn.commit()
    return results


def history(conn, limit=10):
    rows = conn.execute("SELECT result, created_at FROM roulette_spins ORDER BY id DESC LIMIT ?", (limit,))
    return [{"created_at": r["created_at"], "result": json.loads(r["result"])} for r in rows]
