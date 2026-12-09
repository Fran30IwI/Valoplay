"""Proxy de imágenes del CDN de valorant-api.com con caché en disco.

Se usa para dibujar las imágenes en un <canvas> (exportar video) sin depender de CORS.
Solo se permite el host media.valorant-api.com (evita usar el servidor como proxy abierto).
"""
import hashlib
import os
import urllib.request
from urllib.parse import urlparse

from ..errors import AppError

ALLOWED_HOST = "media.valorant-api.com"
MAX_BYTES = 5 * 1024 * 1024


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def validate(url):
    p = urlparse(url or "")
    if p.scheme != "https" or p.hostname != ALLOWED_HOST or p.port not in (None, 443) or p.username:
        raise AppError("URL de imagen no permitida", 400)
    return url


def _download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ValoPlay-Student-Project"})
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(req, timeout=15) as resp:
            ctype = resp.headers.get("Content-Type", "")
            data = resp.read(MAX_BYTES + 1)
    except Exception:
        raise AppError("No se pudo obtener la imagen", 502)
    if not ctype.startswith("image/") or len(data) > MAX_BYTES:
        raise AppError("Contenido no permitido", 502)
    return data, ctype


def get(cache_dir, url):
    """Devuelve (bytes, content_type) desde la caché local o descargando."""
    validate(url)
    os.makedirs(cache_dir, exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()
    body_path, type_path = os.path.join(cache_dir, key + ".bin"), os.path.join(cache_dir, key + ".type")
    if os.path.exists(body_path) and os.path.exists(type_path):
        with open(body_path, "rb") as fh, open(type_path, encoding="utf-8") as ft:
            return fh.read(), ft.read()
    data, ctype = _download(url)
    with open(body_path, "wb") as fh:
        fh.write(data)
    with open(type_path, "w", encoding="utf-8") as ft:
        ft.write(ctype)
    return data, ctype
