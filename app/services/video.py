"""Conversión de video: el navegador graba WebM y acá se convierte a .mov (H.264) con ffmpeg."""
import os
import shutil
import subprocess
import tempfile

from ..errors import AppError

MAX_BYTES = 40 * 1024 * 1024


def ffmpeg_path():
    """ffmpeg del sistema o el binario incluido en el paquete imageio-ffmpeg."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def webm_to_mov(data):
    if not data or len(data) < 1000:
        raise AppError("El video está vacío")
    if len(data) > MAX_BYTES:
        raise AppError("El video es demasiado grande", 413)
    exe = ffmpeg_path()
    if not exe:
        raise AppError("El servidor no tiene ffmpeg (pip install imageio-ffmpeg)", 501)
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = os.path.join(tmp, "in.webm"), os.path.join(tmp, "out.mov")
        with open(src, "wb") as fh:
            fh.write(data)
        cmd = [exe, "-y", "-loglevel", "error", "-i", src,
               "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-r", "30", "-fps_mode", "cfr",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "veryfast",
               "-movflags", "+faststart", "-an", dst]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            raise AppError("La conversión tardó demasiado", 504)
        if proc.returncode != 0 or not os.path.exists(dst):
            raise AppError("No se pudo convertir el video: " + (proc.stderr or "")[-200:], 500)
        with open(dst, "rb") as fh:
            return fh.read()
