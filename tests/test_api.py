import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.services.games import calc_score, normalize  # noqa: E402


@pytest.fixture()
def client(tmp_path):
    app = create_app({"DATABASE": str(tmp_path / "test.db"), "IMAGE_CACHE": str(tmp_path / "img_cache"), "TESTING": True})
    return app.test_client()


def post(client, url, **data):
    return client.post(url, json=data)


# --- Unitarias (UT) ----------------------------------------------------
def test_normalize_ignores_case_accents_symbols():
    assert normalize("  KAY/O ") == "kayo"
    assert normalize("Reyna") == normalize("réyna")


def test_score_decreases_with_failures():
    assert calc_score(0) == 100 and calc_score(2) == 60 and calc_score(4) == 20
    assert calc_score(10) == 20


# --- Catálogo (IT) -----------------------------------------------------
def test_catalog_loaded_from_snapshot(client):
    data = client.get("/api/catalog").get_json()
    assert data["stats"]["agents"] >= 20 and data["stats"]["skins"] > 500
    assert all(a["abilities"] for a in data["agents"])


def test_agent_not_found(client):
    r = client.get("/api/agents/no-existe")
    assert r.status_code == 404 and "error" in r.get_json()


def test_index_page(client):
    r = client.get("/")
    assert r.status_code == 200 and b"ValoPlay" in r.data


# --- Ruleta ------------------------------------------------------------
def test_roulette_unique_agents_and_challenge(client):
    r = post(client, "/api/roulette/spin", players=[{"name": "Fran"}, {"name": "Rival"}, {"name": "X"}])
    res = r.get_json()
    assert r.status_code == 200 and len(res) == 3
    assert len({p["agent"]["uuid"] for p in res}) == 3
    assert all(p["challenge"] for p in res)


def test_roulette_respects_chosen_agent_and_name(client):
    agents = client.get("/api/catalog").get_json()["agents"]
    jett = next(a for a in agents if a["name"] == "Jett")
    res = post(client, "/api/roulette/spin", players=[{"name": "Fran", "agent": jett["uuid"]}, {"name": "Rival"}],
               with_challenge=False).get_json()
    assert res[0]["agent"]["name"] == "Jett" and res[0]["name"] == "Fran"
    assert res[1]["agent"]["name"] != "Jett" and res[0]["challenge"] is None


def test_roulette_role_filter(client):
    res = post(client, "/api/roulette/spin", players=[{"name": "A"}, {"name": "B"}], role="Duelista").get_json()
    assert all(p["agent"]["role"] == "Duelista" for p in res)


def test_roulette_role_per_player(client):
    players = [{"name": "A", "role": "Duelista"}, {"name": "B", "role": "Centinela"}, {"name": "C"}]
    res = post(client, "/api/roulette/spin", players=players).get_json()
    assert res[0]["agent"]["role"] == "Duelista" and res[1]["agent"]["role"] == "Centinela"
    assert len({p["agent"]["name"] for p in res}) == 3
    assert post(client, "/api/roulette/spin", players=[{"name": "A", "role": "Inexistente"}]).status_code == 400


def test_roulette_validation(client):
    assert post(client, "/api/roulette/spin", players=[]).status_code == 400
    assert post(client, "/api/roulette/spin", players=[{}] * 11).status_code == 400


def test_roulette_history_persisted(client):
    post(client, "/api/roulette/spin", players=[{"name": "A"}])
    assert len(client.get("/api/roulette/history").get_json()) == 1


def test_custom_challenges_crud(client):
    r = post(client, "/api/challenges", text="Solo Ghost")
    assert r.status_code == 201
    assert post(client, "/api/challenges", text="Solo Ghost").status_code == 409
    assert post(client, "/api/challenges", text="x").status_code == 400
    assert client.delete(f"/api/challenges/{r.get_json()['id']}").status_code == 204
    assert client.delete("/api/challenges/1").status_code == 404  # los base no se borran


# --- Juegos de adivinar ------------------------------------------------
def answer_of(client, game_id):
    """La API nunca revela la respuesta; los tests la leen directo de la BD."""
    import sqlite3
    path = client.application.config["DATABASE"]
    return sqlite3.connect(path).execute("SELECT answer FROM game_sessions WHERE id=?", (game_id,)).fetchone()[0]


@pytest.mark.parametrize("mode", ["agente", "habilidad", "arma", "skin"])
def test_game_win_first_try(client, mode):
    g = post(client, "/api/games", mode=mode, nickname="Fran").get_json()
    assert "answer" not in g and len(g["hints"]) == 1
    res = post(client, f"/api/games/{g['id']}/guess", guess=answer_of(client, g["id"])).get_json()
    assert res["correct"] and res["status"] == "won" and res["score"] == 100


@pytest.mark.parametrize("mode", ["agente", "habilidad", "arma", "skin"])
def test_game_lose_reveals_answer_and_hints(client, mode):
    g = post(client, "/api/games", mode=mode).get_json()
    for i in range(5):
        res = post(client, f"/api/games/{g['id']}/guess", guess="zzz-incorrecto").get_json()
        if i < 4:
            assert res["status"] == "playing" and len(res["hints"]) == i + 2
    assert res["status"] == "lost" and res["answer"]
    assert post(client, f"/api/games/{g['id']}/guess", guess="x").status_code == 400


def test_game_answer_never_leaked_while_playing(client):
    g = post(client, "/api/games", mode="agente").get_json()
    ans = answer_of(client, g["id"])
    assert ans not in json.dumps(client.get(f"/api/games/{g['id']}").get_json())


def test_game_invalid_mode_and_missing_game(client):
    assert post(client, "/api/games", mode="otro").status_code == 400
    assert client.get("/api/games/nope").status_code == 404
    g = post(client, "/api/games", mode="arma").get_json()
    assert post(client, f"/api/games/{g['id']}/guess", guess="  ").status_code == 400


def test_giveup_and_ranking(client):
    g = post(client, "/api/games", mode="agente", nickname="Fran").get_json()
    assert post(client, f"/api/games/{g['id']}/giveup").get_json()["status"] == "lost"
    g2 = post(client, "/api/games", mode="agente", nickname="Fran").get_json()
    post(client, f"/api/games/{g2['id']}/guess", guess=answer_of(client, g2["id"]))
    rank = client.get("/api/ranking?mode=agente").get_json()
    assert len(rank) == 1 and rank[0]["nickname"] == "Fran" and rank[0]["points"] == 100


def test_options_list(client):
    assert "Jett" in client.get("/api/games/agente/options").get_json()
    assert client.get("/api/games/xx/options").status_code == 400


# --- Kill feed -----------------------------------------------------------
ENTRY = {"killer": "Fran", "killer_agent": None, "weapon": None, "victim": "Rival", "headshot": True}


def test_killfeed_save_list_delete(client):
    r = post(client, "/api/killfeeds", title="Ace", author="Fran", entries=[ENTRY])
    assert r.status_code == 201
    fid = r.get_json()["id"]
    feeds = client.get("/api/killfeeds").get_json()
    assert feeds[0]["entries"][0]["headshot"] is True and feeds[0]["entries"][0]["victim_team"] == "ally"
    assert client.delete(f"/api/killfeeds/{fid}").status_code == 204
    assert client.delete(f"/api/killfeeds/{fid}").status_code == 404


def test_killfeed_validation(client):
    assert post(client, "/api/killfeeds", entries=[]).status_code == 400
    assert post(client, "/api/killfeeds", entries=[{"killer": "", "victim": "x"}]).status_code == 400
    assert post(client, "/api/killfeeds", entries=[ENTRY] * 13).status_code == 400


# --- Salas 1 vs 1 --------------------------------------------------------
def test_room_full_flow(client):
    a = post(client, "/api/rooms", name="Fran").get_json()
    st = client.get(f"/api/rooms/{a['code']}?token={a['token']}").get_json()
    assert st["ready"] is False and st["opponent_agent"] is None

    b = post(client, f"/api/rooms/{a['code']}/join", name="Rival").get_json()
    assert post(client, f"/api/rooms/{a['code']}/join", name="Tercero").status_code == 409

    sa = client.get(f"/api/rooms/{a['code']}?token={a['token']}").get_json()
    sb = client.get(f"/api/rooms/{a['code']}?token={b['token']}").get_json()
    assert sa["ready"] and sa["my_agent"] is None and sb["my_agent"] is None
    assert sa["opponent_agent"]["uuid"] != sb["opponent_agent"]["uuid"]

    # Lo que un jugador ve del rival es el agente secreto del rival
    mover, other = (a, b) if sa["your_turn"] else (b, a)
    view = {a["token"]: sa, b["token"]: sb}
    mover_secret = view[other["token"]]["opponent_agent"]["uuid"]  # lo que el otro ve = secreto del que mueve
    assert post(client, f"/api/rooms/{a['code']}/guess", token=other["token"],
                agent=mover_secret).status_code == 409  # no es su turno

    post(client, f"/api/rooms/{a['code']}/say", token=mover["token"], text="¿Es duelista?")
    wrong = next(x["uuid"] for x in client.get("/api/catalog").get_json()["agents"] if x["uuid"] != mover_secret)
    r = post(client, f"/api/rooms/{a['code']}/guess", token=mover["token"], agent=wrong).get_json()
    assert r["correct"] is False and r["your_turn"] is False and r["winner"] is None
    assert [m["text"] for m in r["messages"]][0] == "¿Es duelista?" and len(r["messages"]) == 2
    assert client.get(f"/api/rooms/{a['code']}?token={other['token']}").get_json()["your_turn"] is True



def test_room_win_and_reveal(client):
    a = post(client, "/api/rooms", name="A").get_json()
    b = post(client, f"/api/rooms/{a['code']}/join", name="B").get_json()
    sa = client.get(f"/api/rooms/{a['code']}?token={a['token']}").get_json()
    sb = client.get(f"/api/rooms/{a['code']}?token={b['token']}").get_json()
    mover, other = (a, b) if sa["your_turn"] else (b, a)
    # El agente secreto del que mueve es lo que ve el OTRO jugador
    other_view = sb if other is b else sa
    secret = other_view["opponent_agent"]["uuid"]
    r = post(client, f"/api/rooms/{a['code']}/guess", token=mover["token"], agent=secret).get_json()
    assert r["correct"] and r["winner"] == mover["slot"] and r["my_agent"]["uuid"] == secret
    assert post(client, f"/api/rooms/{a['code']}/say", token=a["token"], text="hola").status_code == 400


def test_room_errors(client):
    assert client.get("/api/rooms/ZZZZ?token=x").status_code == 404
    a = post(client, "/api/rooms", name="A").get_json()
    assert client.get(f"/api/rooms/{a['code']}?token=malo").status_code == 403
    assert post(client, "/api/rooms", name=" ").status_code == 400
    assert post(client, f"/api/rooms/{a['code']}/guess", token=a["token"], agent="x").status_code == 400


# --- Aim trainer -----------------------------------------------------------
def aim(client, **over):
    data = {"nickname": "Fran", "difficulty": "normal", "reactions": [400, 500, 600], "misses": 1, "expired": 2}
    data.update(over)
    return client.post("/api/aim/scores", json=data)


def test_aim_score_formula():
    from app.services.aim import calc_score
    assert calc_score([], 0, 1300) == 0
    assert calc_score([0], 0, 1000) == 200            # reacción instantánea: 100 + 100
    assert calc_score([1000], 0, 1000) == 100         # justo al límite: sin bono
    assert calc_score([1000], 10, 1000) == 0          # las penalizaciones no bajan de 0


def test_aim_submit_computes_score_server_side(client):
    r = aim(client, score=999999)  # un "score" enviado por el cliente se ignora
    d = r.get_json()
    assert r.status_code == 201
    assert d["hits"] == 3 and d["misses"] == 1 and d["accuracy"] == 0.75 and d["avg_reaction"] == 500
    assert d["score"] == 100 * 3 + round(100 * (900 / 1300)) + round(100 * (800 / 1300)) + round(100 * (700 / 1300)) - 25
    assert d["position"] == 1


def test_aim_ranking_by_difficulty_and_position(client):
    aim(client, nickname="A", reactions=[300] * 10)
    aim(client, nickname="B", reactions=[300] * 20)
    aim(client, nickname="C", difficulty="facil", reactions=[300] * 5)
    normal = client.get("/api/aim/ranking?difficulty=normal").get_json()
    assert [x["nickname"] for x in normal] == ["B", "A"]
    assert len(client.get("/api/aim/ranking?difficulty=facil").get_json()) == 1
    assert aim(client, nickname="D", reactions=[300] * 15).get_json()["position"] == 2


def test_aim_rejects_impossible_or_bad_data(client):
    assert aim(client, difficulty="imposible").status_code == 400
    assert aim(client, reactions=[300] * 80).status_code == 400          # más objetivos de los que pueden aparecer
    assert aim(client, reactions=[10]).status_code == 400                # reacción sobrehumana
    assert aim(client, reactions=[5000]).status_code == 400              # mayor a la vida del objetivo
    assert aim(client, reactions="x").status_code == 400
    assert aim(client, misses=-1).status_code == 400
    assert aim(client, misses=True).status_code == 400
    assert client.get("/api/aim/ranking?difficulty=zzz").status_code == 400


def test_aim_zero_hits_and_default_nick(client):
    d = aim(client, nickname="  ", reactions=[], misses=0, expired=20).get_json()
    assert d["score"] == 0 and d["accuracy"] == 0 and d["nickname"] == "Anónimo"


def test_aim_config(client):
    cfg = client.get("/api/aim/config").get_json()
    assert cfg["duration_ms"] == 30000 and set(cfg["difficulties"]) == {"facil", "normal", "dificil"}


# --- Exportar kill feed a .mov -------------------------------------------------
def _make_webm(tmp_path):
    import subprocess
    from app.services.video import ffmpeg_path
    exe = ffmpeg_path()
    out = tmp_path / "t.webm"
    subprocess.run([exe, "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=30:duration=1",
                    "-c:v", "libvpx", str(out)], check=True)
    return out.read_bytes()


def test_export_mov_converts_webm(client, tmp_path):
    from app.services.video import ffmpeg_path
    if not ffmpeg_path():
        pytest.skip("ffmpeg no disponible")
    assert client.get("/api/killfeeds/export-mov/status").get_json()["available"] is True
    r = client.post("/api/killfeeds/export-mov", data=_make_webm(tmp_path), content_type="video/webm")
    assert r.status_code == 200 and r.mimetype == "video/quicktime"
    assert r.data[4:8] == b"ftyp" and b"qt" in r.data[8:16]   # contenedor QuickTime (.mov)
    assert "killfeed.mov" in r.headers["Content-Disposition"]


def test_export_mov_rejects_empty_and_garbage(client):
    assert client.post("/api/killfeeds/export-mov", data=b"", content_type="video/webm").status_code == 400
    assert client.post("/api/killfeeds/export-mov", data=b"x" * 5000, content_type="video/webm").status_code == 500


# --- Proxy de imágenes ---------------------------------------------------------
def test_image_proxy_rejects_foreign_hosts(client):
    from urllib.parse import quote
    for bad in ["http://media.valorant-api.com/x.png", "https://evil.com/x.png", "https://media.valorant-api.com.evil.com/x.png",
                "https://user@media.valorant-api.com/x.png", "https://media.valorant-api.com:8443/x.png", "file:///etc/passwd", ""]:
        assert client.get("/api/img?url=" + quote(bad, safe="")).status_code == 400, bad


def test_image_proxy_downloads_once_then_uses_cache(client, monkeypatch):
    from urllib.parse import quote
    from app.services import images
    calls = []
    monkeypatch.setattr(images, "_download", lambda url: (calls.append(url) or (b"\x89PNG-fake", "image/png")))
    url = quote("https://media.valorant-api.com/agents/x/icon.png", safe="")
    for _ in range(2):
        r = client.get("/api/img?url=" + url)
        assert r.status_code == 200 and r.mimetype == "image/png" and r.data == b"\x89PNG-fake"
    assert len(calls) == 1  # la segunda salió de la caché en disco
