"""Genera los diagramas UML de ValoPlay como PNG (matplotlib).  python docs/make_uml.py"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uml")
os.makedirs(OUT, exist_ok=True)
INK, BG, ACC, SOFT = "#0f1923", "#ffffff", "#c93644", "#eef2f6"


def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h), dpi=130)
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.text(w / 2, h - 0.25, title, ha="center", va="center", fontsize=15, fontweight="bold", color=INK)
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def class_box(ax, x, y, w, name, attrs, methods=(), stereotype=None):
    lh = 0.27
    head = 0.45 + (0.2 if stereotype else 0)
    ha, hm = max(len(attrs), 1) * lh + 0.15, (len(methods) * lh + 0.15) if methods else 0
    total = head + ha + hm
    ax.add_patch(Rectangle((x, y - total), w, total, fc="white", ec=INK, lw=1.4))
    ax.add_patch(Rectangle((x, y - head), w, head, fc=SOFT, ec=INK, lw=1.4))
    if stereotype:
        ax.text(x + w / 2, y - 0.17, f"«{stereotype}»", ha="center", va="center", fontsize=8, color="#555")
    ax.text(x + w / 2, y - head + 0.22, name, ha="center", va="center", fontsize=10.5, fontweight="bold", color=INK)
    for i, a in enumerate(attrs):
        ax.text(x + 0.1, y - head - 0.2 - i * lh, a, fontsize=8, va="center", family="monospace")
    if methods:
        ax.plot([x, x + w], [y - head - ha, y - head - ha], color=INK, lw=1)
        for i, m in enumerate(methods):
            ax.text(x + 0.1, y - head - ha - 0.2 - i * lh, m, fontsize=8, va="center", family="monospace")
    return (x, y - total, w, total)


def edge(ax, p1, p2, label="", style="-|>", dashed=False, c1="", c2=""):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle=style, color=INK, lw=1.2, ls="--" if dashed else "-", shrinkA=0, shrinkB=0))
    if label:
        ax.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.12, label, ha="center", fontsize=8, color=ACC, backgroundcolor="white")
    if c1:
        ax.text(p1[0] + 0.1, p1[1] + 0.1, c1, fontsize=8, color=INK)
    if c2:
        ax.text(p2[0] - 0.3, p2[1] + 0.1, c2, fontsize=8, color=INK)


# ---------------------------------------------------------------- casos de uso
def use_cases():
    fig, ax = canvas(11, 8.2, "Diagrama de casos de uso")
    ax.add_patch(Rectangle((3, 0.4), 6.6, 6.9, fc="#fafbfc", ec=INK, lw=1.4))
    ax.text(6.3, 7.05, "Sistema ValoPlay", ha="center", fontweight="bold", color=ACC)

    def actor(x, y, name):
        ax.add_patch(plt.Circle((x, y + 0.55), 0.17, fc="white", ec=INK, lw=1.4))
        ax.plot([x, x], [y + 0.38, y - 0.15], color=INK, lw=1.4)
        ax.plot([x - 0.3, x + 0.3], [y + 0.25, y + 0.25], color=INK, lw=1.4)
        ax.plot([x, x - 0.25], [y - 0.15, y - 0.6], color=INK, lw=1.4)
        ax.plot([x, x + 0.25], [y - 0.15, y - 0.6], color=INK, lw=1.4)
        ax.text(x, y - 0.75, name, ha="center", va="top", fontsize=10, fontweight="bold")
        return x, y

    def uc(x, y, text):
        ax.add_patch(Ellipse((x, y), 3.0, 0.62, fc="white", ec=INK, lw=1.2))
        ax.text(x, y, text, ha="center", va="center", fontsize=8.5)
        return x, y

    actor(1.2, 4.0, "Jugador")
    actor(10.4, 2.2, "Rival\n(2.º jugador)")
    cases = ["Sortear agentes con desafío", "Elegir nombre y agente", "Gestionar desafíos propios", "Adivinar agente / habilidad",
             "Adivinar arma / skin", "Ver ranking", "Crear kill feed", "Guardar / borrar kill feed", "Exportar kill feed a video .mov",
             "Jugar aim trainer (30 s)", "Crear sala de duelo", "Unirse a sala por código"]
    pts = {}
    for i, t in enumerate(cases):
        y = 6.7 - i * 0.54
        pts[t] = (6.3, y)
        ax.add_patch(Ellipse((6.3, y), 3.2, 0.46, fc="white", ec=INK, lw=1.2))
        ax.text(6.3, y, t, ha="center", va="center", fontsize=8.5)
        edge(ax, (1.55, 4.1), (4.7, y), style="-")
    for t in ("Crear sala de duelo", "Unirse a sala por código"):
        edge(ax, (10.1, 2.2), (7.9, pts[t][1]), style="-")
    save(fig, "01_casos_de_uso.png")


# ---------------------------------------------------------------- clases
def classes():
    fig, ax = canvas(16.5, 10.4, "Diagrama de clases (dominio y servicios)")
    A = class_box(ax, 0.3, 9.4, 3.3, "Agent", ["uuid: str", "name: str", "role: str", "portrait: str", "release_year: int", "abilities: list"], ["to_dict()", "summary()"])
    B = class_box(ax, 0.3, 4.9, 3.3, "Ability", ["id: int", "agent_uuid: str", "slot: str (C/Q/E/X)", "name: str", "icon: str"], ["to_dict()"])
    W = class_box(ax, 4.7, 9.4, 3.0, "Weapon", ["uuid: str", "name: str", "category: str", "cost: int", "killfeed_icon: str"], ["to_dict()"])
    S = class_box(ax, 4.7, 5.4, 3.0, "Skin", ["uuid: str", "weapon_uuid: str", "name: str", "image: str"], ["to_dict()"])
    C = class_box(ax, 9.0, 9.4, 3.3, "Catalog", ["conn: Connection"], ["agents(role)", "agent(uuid)", "abilities()", "weapons()", "skins(weapon)"], "service")
    G = class_box(ax, 13.3, 9.4, 2.9, "GameService", ["MODES, MAX_ATTEMPTS"], ["start(mode)", "guess(id, text)", "give_up(id)", "ranking(mode)", "calc_score(n)"], "service")
    R = class_box(ax, 9.0, 5.6, 3.3, "RouletteService", [], ["spin(players, role)", "add_challenge(text)", "list_challenges()", "history()"], "service")
    M = class_box(ax, 13.3, 5.9, 2.9, "RoomService", [], ["create(name)", "join(code, name)", "say(token, text)", "guess(token, agent)", "state(token)"], "service")
    K = class_box(ax, 9.0, 2.4, 3.3, "KillFeedService", [], ["save(title, entries)", "list_all()", "delete(id)"], "service")
    # composición / asociaciones (accurate edges from box geometry)
    edge(ax, (A[0] + 1.6, A[1]), (B[0] + 1.6, B[1] + B[3]), "1 .. 4", style="-|>")
    edge(ax, (W[0] + 1.5, W[1]), (S[0] + 1.5, S[1] + S[3]), "1 .. *", style="-|>")
    # dependencias de servicios hacia Catalog (punteadas)
    edge(ax, (G[0], 8.3), (C[0] + C[2], 8.3), "«use»", style="->", dashed=True)
    edge(ax, (R[0] + R[2] / 2, R[1] + R[3]), (C[0] + C[2] / 2, C[1]), "«use»", style="->", dashed=True)
    edge(ax, (M[0], M[1] + M[3] - 0.4), (C[0] + C[2], C[1] + 0.4), "«use»", style="->", dashed=True)
    edge(ax, (C[0], 8.3), (W[0] + W[2], 8.3), "construye", style="->", dashed=True)
    ax.text(0.3, 1.4, "Catalog construye los modelos Agent, Ability, Weapon y Skin a partir de filas SQLite.\n"
            "GameService, RouletteService y RoomService consultan el catálogo (dependencia «use»).\n"
            "KillFeedService solo persiste feeds (JSON) y no depende del catálogo.", fontsize=9.5, color="#444")
    save(fig, "02_clases.png")


# ---------------------------------------------------------------- ER
def er():
    fig, ax = canvas(15, 10, "Modelo entidad-relación (SQLite)")
    ag = class_box(ax, 0.3, 9.0, 3.2, "agents", ["PK uuid", "name, role", "icon, portrait", "killfeed_icon", "release_year"])
    ab = class_box(ax, 0.3, 5.3, 3.2, "abilities", ["PK id", "FK agent_uuid", "slot, name", "description, icon"])
    we = class_box(ax, 4.4, 9.0, 3.2, "weapons", ["PK uuid", "name, category", "cost", "icon, killfeed_icon"])
    sk = class_box(ax, 4.4, 5.8, 3.2, "skins", ["PK uuid", "FK weapon_uuid", "name", "image"])
    gs = class_box(ax, 8.5, 9.0, 3.2, "game_sessions", ["PK id", "mode, answer", "extra (JSON)", "attempts, max_attempts", "status, score"])
    sc = class_box(ax, 8.5, 5.5, 3.2, "scores", ["PK id", "FK game_id (UNIQUE)", "nickname, mode", "points, won, attempts"])
    ro = class_box(ax, 12.0, 9.0, 2.8, "rooms", ["PK code", "turn", "winner_slot"])
    rp = class_box(ax, 12.0, 6.6, 2.8, "room_players", ["PK id", "FK room_code", "slot, name", "token (UNIQUE)", "secret_agent"])
    rm = class_box(ax, 12.0, 3.3, 2.8, "room_messages", ["PK id", "FK room_code", "slot, text"])
    class_box(ax, 0.3, 2.9, 3.2, "challenges", ["PK id", "text (UNIQUE)", "is_custom"])
    class_box(ax, 4.4, 2.9, 3.2, "killfeeds", ["PK id", "title, author", "entries (JSON)"])
    class_box(ax, 8.5, 2.9, 3.2, "roulette_spins", ["PK id", "result (JSON)"])
    class_box(ax, 8.5, 1.65, 3.2, "aim_scores", ["PK id", "nickname, difficulty", "score, hits, misses, expired", "accuracy, avg_reaction"])
    edge(ax, (ag[0] + 1.6, ag[1]), (ab[0] + 1.6, ab[1] + ab[3]), "1 : N", style="-")
    edge(ax, (we[0] + 1.6, we[1]), (sk[0] + 1.6, sk[1] + sk[3]), "1 : N", style="-")
    edge(ax, (gs[0] + 1.6, gs[1]), (sc[0] + 1.6, sc[1] + sc[3]), "1 : 1", style="-")
    edge(ax, (ro[0] + 1.4, ro[1]), (rp[0] + 1.4, rp[1] + rp[3]), "1 : 2", style="-")
    edge(ax, (rp[0] + 1.4, rp[1]), (rm[0] + 1.4, rm[1] + rm[3]), "", style="-")
    ax.text(13.5, 4.1, "1 : N", fontsize=8, color=ACC)
    ax.text(0.3, 0.7, "room_players.secret_agent referencia lógicamente a agents.uuid (sin FK: es un dato del juego).\n"
            "challenges, killfeeds, roulette_spins y aim_scores son tablas independientes de la aplicación.", fontsize=9, color="#444")
    save(fig, "03_entidad_relacion.png")

# ---------------------------------------------------------------- secuencia
def sequence():
    fig, ax = canvas(13, 8, "Diagrama de secuencia — Adivinar (CU: intentar una respuesta)")
    names = ["Jugador", "Navegador\n(app.js)", "API Flask\n(/api/games)", "GameService", "SQLite"]
    xs = [1.3, 3.8, 6.4, 9.0, 11.6]
    for n, x in zip(names, xs):
        ax.add_patch(FancyBboxPatch((x - 0.85, 6.7), 1.7, 0.7, boxstyle="round,pad=0.02", fc=SOFT, ec=INK, lw=1.3))
        ax.text(x, 7.05, n, ha="center", va="center", fontsize=9, fontweight="bold")
        ax.plot([x, x], [6.7, 0.5], color="#888", lw=1, ls="--")

    def msg(i, j, y, text, ret=False):
        ax.annotate("", xy=(xs[j], y), xytext=(xs[i], y), arrowprops=dict(arrowstyle="->" if not ret else "-|>", color=INK, lw=1.3, ls="--" if ret else "-"))
        ax.text((xs[i] + xs[j]) / 2, y + 0.1, text, ha="center", fontsize=8.5, color=ACC if not ret else "#333")

    msg(0, 1, 6.2, "escribe respuesta + Enter")
    msg(1, 2, 5.6, "POST /games/{id}/guess {guess}")
    msg(2, 3, 5.0, "guess(conn, id, text)")
    msg(3, 4, 4.4, "SELECT game_sessions")
    msg(4, 3, 3.9, "fila (answer, attempts)", True)
    ax.text(9.0, 3.5, "normalize(texto) == normalize(answer)?", ha="center", fontsize=8.5, bbox=dict(fc="#fff8e1", ec="#e0b000"))
    msg(3, 4, 2.9, "UPDATE attempts / status / score")
    msg(3, 4, 2.4, "INSERT scores (si terminó)")
    msg(3, 2, 1.8, "estado + pistas visibles", True)
    msg(2, 1, 1.3, "200 JSON (correct, hints, status)", True)
    msg(1, 0, 0.8, "muestra pista nueva / resultado", True)
    save(fig, "04_secuencia_adivinar.png")


def sequence_room():
    fig, ax = canvas(13, 7.5, "Diagrama de secuencia — Duelo 1 vs 1")
    names = ["Jugador A", "API /rooms", "SQLite", "Jugador B"]
    xs = [1.6, 5.2, 8.3, 11.6]
    for n, x in zip(names, xs):
        ax.add_patch(FancyBboxPatch((x - 0.85, 6.3), 1.7, 0.6, boxstyle="round,pad=0.02", fc=SOFT, ec=INK, lw=1.3))
        ax.text(x, 6.6, n, ha="center", va="center", fontsize=9, fontweight="bold")
        ax.plot([x, x], [6.3, 0.4], color="#888", lw=1, ls="--")

    def msg(i, j, y, text, ret=False):
        ax.annotate("", xy=(xs[j], y), xytext=(xs[i], y), arrowprops=dict(arrowstyle="-|>" if ret else "->", color=INK, lw=1.3, ls="--" if ret else "-"))
        ax.text((xs[i] + xs[j]) / 2, y + 0.1, text, ha="center", fontsize=8.5, color="#333" if ret else ACC)

    msg(0, 1, 5.8, "POST /rooms {name}")
    msg(1, 2, 5.35, "INSERT rooms, room_players(slot 1)")
    msg(1, 0, 4.9, "{code, token}", True)
    msg(3, 1, 4.4, "POST /rooms/{code}/join {name}")
    msg(1, 2, 3.95, "asigna agentes secretos distintos + turno")
    msg(1, 3, 3.5, "{token, slot 2}", True)
    msg(0, 1, 3.0, "GET /rooms/{code}?token (polling 2 s)")
    msg(1, 0, 2.6, "agente del rival (NO el propio)", True)
    msg(3, 1, 2.1, "POST say / guess (en su turno)")
    msg(1, 2, 1.65, "UPDATE turno / ganador + mensaje")
    msg(0, 1, 1.15, "GET estado → ve el chat y el turno")
    save(fig, "05_secuencia_duelo.png")


# ---------------------------------------------------------------- arquitectura / despliegue
def architecture():
    fig, ax = canvas(12, 6.4, "Arquitectura y despliegue")
    layers = [("Navegador (cliente)", "HTML · CSS · JavaScript (SPA, fetch)", 5.0, "#e8f4ff"),
              ("API REST Flask", "routes/api.py · routes/pages.py", 3.65, "#fff4e0"),
              ("Servicios (lógica)", "games · roulette · rooms · killfeed · aim · video · images · catalog", 2.3, "#e9f7ec"),
              ("Datos", "SQLite (valoplay.db) · snapshot JSON de valorant-api.com", 0.95, "#f6e9f7")]
    for n, d, y, c in layers:
        ax.add_patch(FancyBboxPatch((1.2, y), 7.3, 1.05, boxstyle="round,pad=0.03", fc=c, ec=INK, lw=1.4))
        ax.text(4.85, y + 0.72, n, ha="center", fontweight="bold", fontsize=11)
        ax.text(4.85, y + 0.32, d, ha="center", fontsize=9)
    for y in (5.0, 3.65, 2.3):
        edge(ax, (4.85, y), (4.85, y - 0.3), style="<|-|>")
    ax.add_patch(FancyBboxPatch((9.4, 2.9), 2.2, 1.3, boxstyle="round,pad=0.03", fc="#fff", ec=ACC, lw=1.6, ls="--"))
    ax.text(10.5, 3.75, "valorant-api.com", ha="center", fontweight="bold", fontsize=9.5)
    ax.text(10.5, 3.3, "(solo al actualizar\nel catálogo)", ha="center", fontsize=8)
    edge(ax, (9.4, 3.3), (8.5, 1.9), style="->", dashed=True, label="")
    ax.text(10.4, 1.5, "scripts/update_snapshot.py", ha="center", fontsize=8, color=ACC)
    save(fig, "06_arquitectura.png")


if __name__ == "__main__":
    use_cases(); classes(); er(); sequence(); sequence_room(); architecture()
    print("PNG generados en", OUT)



