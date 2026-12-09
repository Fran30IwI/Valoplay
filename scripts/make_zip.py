"""Empaqueta el proyecto listo para subir a Hostinger.

Uso: python scripts/make_zip.py
Salida: entregables/valoplay_hostinger.zip (sin base de datos, caché ni archivos temporales).
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "entregables" / "valoplay_hostinger.zip"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".venv", "venv", "instance", "entregables", ".claude", ".git"}
SKIP_SUFFIX = {".pyc", ".db"}
SKIP_NAMES = {".env"}

OUT.parent.mkdir(exist_ok=True)
count = 0
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if path.is_dir() or SKIP_DIRS & set(rel.parts):
            continue
        if path.suffix in SKIP_SUFFIX or path.name in SKIP_NAMES:
            continue
        z.write(path, rel.as_posix())
        count += 1
print(f"{count} archivos -> {OUT} ({OUT.stat().st_size // 1024} KB)")

# Landing estática: se sube sola al hosting común (public_html)
LANDING = ROOT / "landing"
OUT2 = ROOT / "entregables" / "valoplay_landing.zip"
with zipfile.ZipFile(OUT2, "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted(LANDING.rglob("*")):
        if path.is_file():
            z.write(path, path.relative_to(LANDING).as_posix())
print(f"landing -> {OUT2} ({OUT2.stat().st_size // 1024} KB)")
