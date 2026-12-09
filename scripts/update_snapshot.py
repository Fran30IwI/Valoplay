"""Descarga el catálogo de valorant-api.com y actualiza data/valorant_snapshot.json."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app.services.sync import fetch_snapshot  # noqa: E402

if __name__ == "__main__":
    snap = fetch_snapshot()
    out = os.path.join(ROOT, "data", "valorant_snapshot.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, ensure_ascii=False)
    print({k: len(v) for k, v in snap.items()}, "->", out)
