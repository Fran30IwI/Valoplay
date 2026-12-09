"""ValoPlay: juegos y herramientas para la comunidad de Valorant."""
import os

from flask import Flask

from . import db

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app(test_config=None):
    app = Flask(__name__, instance_path=os.path.join(BASE_DIR, "instance"))
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("VALOPLAY_SECRET", "dev"),
        DATABASE=os.path.join(app.instance_path, "valoplay.db"),
        SNAPSHOT=os.path.join(BASE_DIR, "data", "valorant_snapshot.json"),
        IMAGE_CACHE=os.path.join(app.instance_path, "img_cache"),
        JSON_AS_ASCII=False,
        MAX_CONTENT_LENGTH=45 * 1024 * 1024,  # videos grabados para exportar
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    db.ensure_database(app)

    from .routes.api import bp as api_bp
    from .routes.pages import bp as pages_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    return app
