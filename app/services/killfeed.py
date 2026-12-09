"""Creador de kill feeds: guarda y recupera feeds armados por el usuario."""
import json

from ..errors import AppError, NotFound

MAX_ENTRIES = 12


def _clean_entry(e):
    killer = (e.get("killer") or "").strip()[:20]
    victim = (e.get("victim") or "").strip()[:20]
    if not killer or not victim:
        raise AppError("Cada fila necesita killer y víctima")
    return {
        "killer": killer, "killer_agent": e.get("killer_agent") or None,
        "killer_team": "enemy" if e.get("killer_team") == "enemy" else "ally",
        "weapon": e.get("weapon") or None,
        "victim": victim, "victim_agent": e.get("victim_agent") or None,
        "victim_team": "enemy" if e.get("victim_team") == "enemy" else "ally",
        "headshot": bool(e.get("headshot")), "wallbang": bool(e.get("wallbang")),
    }


def save(conn, title, author, entries):
    title = (title or "").strip()[:60] or "Mi kill feed"
    if not entries or len(entries) > MAX_ENTRIES:
        raise AppError(f"Un feed debe tener entre 1 y {MAX_ENTRIES} filas")
    cleaned = [_clean_entry(e) for e in entries]
    cur = conn.execute("INSERT INTO killfeeds (title, author, entries) VALUES (?,?,?)",
                       (title, (author or "").strip()[:20], json.dumps(cleaned)))
    conn.commit()
    return get(conn, cur.lastrowid)


def get(conn, feed_id):
    r = conn.execute("SELECT * FROM killfeeds WHERE id = ?", (feed_id,)).fetchone()
    if not r:
        raise NotFound("Feed inexistente")
    return {"id": r["id"], "title": r["title"], "author": r["author"],
            "entries": json.loads(r["entries"]), "created_at": r["created_at"]}


def list_all(conn, limit=20):
    rows = conn.execute("SELECT id FROM killfeeds ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [get(conn, r["id"]) for r in rows]


def delete(conn, feed_id):
    cur = conn.execute("DELETE FROM killfeeds WHERE id = ?", (feed_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise NotFound("Feed inexistente")
