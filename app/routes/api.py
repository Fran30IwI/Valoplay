"""API REST (JSON) de ValoPlay."""
from flask import Blueprint, Response, current_app, jsonify, request

from ..db import get_db
from ..errors import AppError
from ..services import aim, games, images, killfeed, roulette, rooms, video
from ..services.catalog import Catalog

bp = Blueprint("api", __name__)


@bp.errorhandler(AppError)
def handle_app_error(err):
    return jsonify(error=err.message), err.status


def body():
    return request.get_json(silent=True) or {}


# --- catálogo --------------------------------------------------------
@bp.get("/catalog")
def catalog():
    cat = Catalog(get_db())
    return jsonify(
        agents=[a.to_dict() for a in cat.agents(with_abilities=True)],
        weapons=[w.to_dict() for w in cat.weapons()],
        roles=cat.roles(), stats=cat.stats())


@bp.get("/agents/<uuid>")
def agent_detail(uuid):
    return jsonify(Catalog(get_db()).agent(uuid).to_dict())


@bp.get("/weapons/<uuid>/skins")
def weapon_skins(uuid):
    cat = Catalog(get_db())
    return jsonify(weapon=cat.weapon(uuid).to_dict(), skins=[s.to_dict() for s in cat.skins(uuid)])


# --- ruleta ----------------------------------------------------------
@bp.get("/challenges")
def challenges():
    return jsonify(roulette.list_challenges(get_db()))


@bp.post("/challenges")
def challenge_add():
    return jsonify(roulette.add_challenge(get_db(), body().get("text"))), 201


@bp.delete("/challenges/<int:cid>")
def challenge_delete(cid):
    roulette.delete_challenge(get_db(), cid)
    return "", 204


@bp.post("/roulette/spin")
def roulette_spin():
    b = body()
    results = roulette.spin(get_db(), b.get("players") or [], role=b.get("role"),
                            unique=b.get("unique", True), with_challenge=b.get("with_challenge", True))
    return jsonify(results)


@bp.get("/roulette/history")
def roulette_history():
    return jsonify(roulette.history(get_db()))


# --- juegos de adivinar ----------------------------------------------
@bp.get("/games/<mode>/options")
def game_options(mode):
    return jsonify(games.options(get_db(), mode))


@bp.post("/games")
def game_start():
    b = body()
    return jsonify(games.start(get_db(), b.get("mode"), b.get("nickname"))), 201


@bp.get("/games/<game_id>")
def game_state(game_id):
    return jsonify(games.state(get_db(), game_id))


@bp.post("/games/<game_id>/guess")
def game_guess(game_id):
    return jsonify(games.guess(get_db(), game_id, body().get("guess")))


@bp.post("/games/<game_id>/giveup")
def game_giveup(game_id):
    return jsonify(games.give_up(get_db(), game_id))


@bp.get("/ranking")
def ranking():
    return jsonify(games.ranking(get_db(), request.args.get("mode")))


# --- imágenes (proxy con caché) ---------------------------------------
@bp.get("/img")
def image_proxy():
    data, ctype = images.get(current_app.config["IMAGE_CACHE"], request.args.get("url", ""))
    return Response(data, mimetype=ctype, headers={"Cache-Control": "public, max-age=604800"})


# --- aim trainer -----------------------------------------------------
@bp.get("/aim/config")
def aim_config():
    return jsonify(aim.config())


@bp.post("/aim/scores")
def aim_submit():
    b = body()
    return jsonify(aim.submit(get_db(), b.get("nickname"), b.get("difficulty"), b.get("reactions"),
                              b.get("misses", 0), b.get("expired", 0))), 201


@bp.get("/aim/ranking")
def aim_ranking():
    return jsonify(aim.ranking(get_db(), request.args.get("difficulty", "normal")))


# --- kill feed -------------------------------------------------------
@bp.get("/killfeeds")
def feeds():
    return jsonify(killfeed.list_all(get_db()))


@bp.post("/killfeeds")
def feed_save():
    b = body()
    return jsonify(killfeed.save(get_db(), b.get("title"), b.get("author"), b.get("entries"))), 201


@bp.post("/killfeeds/export-mov")
def feed_export_mov():
    """Recibe el WebM grabado en el navegador y devuelve un .mov (H.264)."""
    mov = video.webm_to_mov(request.get_data())
    return Response(mov, mimetype="video/quicktime",
                    headers={"Content-Disposition": 'attachment; filename="killfeed.mov"'})


@bp.get("/killfeeds/export-mov/status")
def feed_export_status():
    return jsonify(available=video.ffmpeg_path() is not None)


@bp.delete("/killfeeds/<int:fid>")
def feed_delete(fid):
    killfeed.delete(get_db(), fid)
    return "", 204


# --- salas 1 vs 1 ----------------------------------------------------
@bp.post("/rooms")
def room_create():
    return jsonify(rooms.create(get_db(), body().get("name"))), 201


@bp.post("/rooms/<code>/join")
def room_join(code):
    return jsonify(rooms.join(get_db(), code, body().get("name")))


@bp.get("/rooms/<code>")
def room_state(code):
    return jsonify(rooms.state(get_db(), code, request.args.get("token", "")))


@bp.post("/rooms/<code>/say")
def room_say(code):
    b = body()
    return jsonify(rooms.say(get_db(), code, b.get("token", ""), b.get("text")))


@bp.post("/rooms/<code>/guess")
def room_guess(code):
    b = body()
    return jsonify(rooms.guess(get_db(), code, b.get("token", ""), b.get("agent")))


@bp.post("/rooms/<code>/pass")
def room_pass(code):
    return jsonify(rooms.pass_turn(get_db(), code, body().get("token", "")))
