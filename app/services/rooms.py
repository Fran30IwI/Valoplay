"""Salas 1 vs 1: "adivina tu agente".

Cada jugador recibe un agente secreto que ve SOLO el rival. Por turnos se
hacen preguntas de sí/no por chat y, en su turno, cada uno puede arriesgar
cuál es su agente. Quien acierta primero gana; un error pasa el turno.
"""
import random
import secrets
import string

from ..errors import AppError, NotFound
from .catalog import Catalog

CODE_CHARS = string.ascii_uppercase.replace("O", "").replace("I", "")


def _room(conn, code):
    r = conn.execute("SELECT * FROM rooms WHERE code = ?", ((code or "").upper(),)).fetchone()
    if not r:
        raise NotFound("Sala inexistente")
    return r


def _players(conn, code):
    return conn.execute("SELECT * FROM room_players WHERE room_code = ? ORDER BY slot", (code,)).fetchall()


def _clean_name(name):
    name = (name or "").strip()[:20]
    if not name:
        raise AppError("Elegí un nombre")
    return name


def create(conn, name):
    name = _clean_name(name)
    for _ in range(10):
        code = "".join(random.choice(CODE_CHARS) for _ in range(4))
        if not conn.execute("SELECT 1 FROM rooms WHERE code = ?", (code,)).fetchone():
            break
    else:
        raise AppError("No se pudo crear la sala", 500)
    token = secrets.token_hex(8)
    conn.execute("INSERT INTO rooms (code) VALUES (?)", (code,))
    conn.execute("INSERT INTO room_players (room_code, slot, name, token) VALUES (?,1,?,?)", (code, name, token))
    conn.commit()
    return {"code": code, "token": token, "slot": 1}


def join(conn, code, name):
    name = _clean_name(name)
    room = _room(conn, code)
    players = _players(conn, room["code"])
    if len(players) >= 2:
        raise AppError("La sala está llena", 409)
    agents = [a.uuid for a in Catalog(conn).agents()]
    a1, a2 = random.sample(agents, 2)
    token = secrets.token_hex(8)
    with conn:
        conn.execute("INSERT INTO room_players (room_code, slot, name, token) VALUES (?,2,?,?)",
                     (room["code"], name, token))
        conn.execute("UPDATE room_players SET secret_agent=? WHERE room_code=? AND slot=1", (a1, room["code"]))
        conn.execute("UPDATE room_players SET secret_agent=? WHERE room_code=? AND slot=2", (a2, room["code"]))
        conn.execute("UPDATE rooms SET turn = ? WHERE code = ?", (random.choice([1, 2]), room["code"]))
    return {"code": room["code"], "token": token, "slot": 2}


def _me(conn, code, token):
    for p in _players(conn, code):
        if p["token"] == token:
            return p
    raise AppError("Token inválido", 403)


def state(conn, code, token):
    room = _room(conn, code)
    me = _me(conn, room["code"], token)
    players = _players(conn, room["code"])
    opponent = next((p for p in players if p["slot"] != me["slot"]), None)
    cat = Catalog(conn)
    ready = len(players) == 2
    result = {
        "code": room["code"], "ready": ready, "me": {"slot": me["slot"], "name": me["name"]},
        "opponent": {"slot": opponent["slot"], "name": opponent["name"]} if opponent else None,
        "turn": room["turn"], "your_turn": ready and room["turn"] == me["slot"],
        "winner": room["winner_slot"],
        # El agente propio nunca se envía hasta que la partida termina.
        "opponent_agent": cat.agent(opponent["secret_agent"]).summary() if ready and opponent else None,
        "my_agent": None,
        "messages": [dict(m) for m in conn.execute(
            "SELECT id, slot, text FROM room_messages WHERE room_code=? ORDER BY id", (room["code"],))],
    }
    if room["winner_slot"] and me["secret_agent"]:
        result["my_agent"] = cat.agent(me["secret_agent"]).summary()
    return result


def say(conn, code, token, text):
    room = _room(conn, code)
    me = _me(conn, room["code"], token)
    text = (text or "").strip()[:140]
    if not text:
        raise AppError("Mensaje vacío")
    if room["winner_slot"]:
        raise AppError("La partida terminó")
    conn.execute("INSERT INTO room_messages (room_code, slot, text) VALUES (?,?,?)",
                 (room["code"], me["slot"], text))
    conn.commit()
    return state(conn, code, token)


def guess(conn, code, token, agent_uuid):
    room = _room(conn, code)
    me = _me(conn, room["code"], token)
    if len(_players(conn, room["code"])) < 2:
        raise AppError("Esperando al rival")
    if room["winner_slot"]:
        raise AppError("La partida terminó")
    if room["turn"] != me["slot"]:
        raise AppError("No es tu turno", 409)
    cat = Catalog(conn)
    guessed = cat.agent(agent_uuid)
    correct = guessed.uuid == me["secret_agent"]
    with conn:
        if correct:
            conn.execute("UPDATE rooms SET winner_slot=? WHERE code=?", (me["slot"], room["code"]))
        else:
            conn.execute("UPDATE rooms SET turn=? WHERE code=?", (3 - me["slot"], room["code"]))
        verdict = "¡acertó!" if correct else "falló"
        conn.execute("INSERT INTO room_messages (room_code, slot, text) VALUES (?,?,?)",
                     (room["code"], me["slot"], f"🎯 Arriesgó {guessed.name} y {verdict}"))
    st = state(conn, code, token)
    st["correct"] = correct
    return st


def pass_turn(conn, code, token):
    room = _room(conn, code)
    me = _me(conn, room["code"], token)
    if room["winner_slot"] or room["turn"] != me["slot"]:
        raise AppError("No podés pasar el turno ahora", 409)
    conn.execute("UPDATE rooms SET turn=? WHERE code=?", (3 - me["slot"], room["code"]))
    conn.commit()
    return state(conn, code, token)
