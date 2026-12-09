"""Punto de entrada WSGI para hosting con Passenger (por ejemplo "Python App" de Hostinger).

El panel suele pedir "archivo de inicio" y "variable de aplicación":
    archivo: passenger_wsgi.py     variable: application

Si existe un archivo .env junto a este, se leen sus variables (no pisa las ya definidas).
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

env_file = os.path.join(BASE, ".env")
if os.path.isfile(env_file):
    with open(env_file, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())

from app import create_app  # noqa: E402

application = create_app()
