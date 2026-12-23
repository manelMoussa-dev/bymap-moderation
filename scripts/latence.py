"""Latence par requête à travers l'API (client de test, sans réseau)."""
import os
import platform
import time

import numpy as np
from fastapi.testclient import TestClient

from app.main import app
from app.modele import RACINE, charger


def mesurer(appel, entrees):
    durees = []
    for e in entrees:
        t = time.perf_counter()
        assert appel(e).status_code == 200
        durees.append(1000 * (time.perf_counter() - t))
    return durees


if __name__ == "__main__":
    textes = list(charger()["texte"])
    images = [p.read_bytes() for p in sorted((RACINE / "images").glob("*.png"))]
    with TestClient(app) as c:
        texte = lambda t: c.post("/moderate/text", json={"texte": t})
        image = lambda b: c.post("/moderate/image", files={"fichier": ("i.png", b, "image/png")})
        mesurer(texte, textes[:20])  # échauffement
        res = {"POST /moderate/text": mesurer(texte, textes * 3), "POST /moderate/image": mesurer(image, images * 3)}
    L = ["# Latence (fichier généré par `python -m scripts.latence`)", "",
         f"Machine : {os.cpu_count()} cœurs, {platform.system()}, Python {platform.python_version()}. Une requête à la fois, sans réseau.", "",
         "| Route | Requêtes | p50 | p95 | p99 |", "|---|---:|---:|---:|---:|"]
    for k, v in res.items():
        L.append(f"| `{k}` | {len(v)} | " + " | ".join(f"{np.percentile(v, p):.1f} ms" for p in (50, 95, 99)) + " |")
    (RACINE / "reports" / "latence.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
