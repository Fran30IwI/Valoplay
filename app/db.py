"""Acceso a la base de datos SQLite (una conexión por request)."""
import json
import os
import sqlite3

from flask import current_app, g

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")

DEFAULT_CHALLENGES = [
    "Solo pistolas toda la partida",
    "Prohibido usar la ulti",
    "Solo Sheriff",
    "Compra solo escopetas",
    "Sin habilidades: solo tiros",
    "Jugá toda la ronda agachado",
    "Solo Classic (pistola inicial)",
    "Solo francotiradores",
    "Prohibido comprar escudo",
    "Hablá solo con callouts inventados",
    "Solo cuchillo en la ronda de pistolas",
    "Rushear B todas las rondas",
]


def connect(path):
    conn = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def create_schema(conn):
    with open(SCHEMA_PATH, encoding="utf-8") as fh:
        conn.executescript(fh.read())


def seed_challenges(conn):
    if conn.execute("SELECT COUNT(*) FROM challenges").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO challenges (text, is_custom) VALUES (?, 0)",
            [(c,) for c in DEFAULT_CHALLENGES],
        )
        conn.commit()


def ensure_database(app):
    """Crea el esquema y, si el catálogo está vacío, lo carga desde el snapshot."""
    from .services.sync import load_snapshot

    conn = connect(app.config["DATABASE"])
    try:
        create_schema(conn)
        seed_challenges(conn)
        empty = conn.execute("SELECT COUNT(*) FROM agents").fetchone()[0] == 0
        snapshot = app.config.get("SNAPSHOT")
        if empty and snapshot and os.path.exists(snapshot):
            with open(snapshot, encoding="utf-8") as fh:
                load_snapshot(conn, json.load(fh))
    finally:
        conn.close()


def reset_database(app):
    path = app.config["DATABASE"]
    if os.path.exists(path):
        os.remove(path)
    ensure_database(app)


def init_app(app):
    app.teardown_appcontext(close_db)
