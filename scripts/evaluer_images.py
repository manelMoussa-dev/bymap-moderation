"""Passe les images dans l'OCR puis dans la cascade, et mesure les deux."""
import csv

import joblib

from app.cascade import Cascade
from app.main import moderer_image
from app.modele import FICHIER_MODELE, RACINE
from app.normalisation import normaliser


def distance(a: str, b: str) -> int:
    ligne = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prec, ligne[0] = ligne[0], i
        for j, cb in enumerate(b, 1):
            prec, ligne[j] = ligne[j], min(ligne[j] + 1, ligne[j - 1] + 1, prec + (ca != cb))
    return ligne[-1]


if __name__ == "__main__":
    cascade = Cascade(**joblib.load(FICHIER_MODELE))
    L = ["# Résultats sur images (fichier généré par `python -m scripts.evaluer_images`)", "",
         "CER : part de caractères mal lus. « Texte parfait » : décision de la cascade sur le texte exact, sans OCR.", "",
         "| Image | Écriture | Annotée | Prédite | Étape | À revoir | CER | OCR | Texte parfait |", "|---|---|---|---|---|---|---:|---:|---|"]
    ok = ok_parfait = 0
    cers, lus = {}, []
    with open(RACINE / "images" / "verite.csv", encoding="utf-8") as f:
        verites = list(csv.DictReader(f))
    for v in verites:
        r = moderer_image(cascade, (RACINE / "images" / v["fichier"]).read_bytes())
        attendu = normaliser(v["texte"].replace(" / ", " "))
        cer = distance(attendu, normaliser(r.texte_lu)) / len(attendu)
        parfait = cascade.decider(v["texte"].replace(" / ", "\n"))
        ok += r.etiquette == v["etiquette"]
        ok_parfait += parfait.etiquette == v["etiquette"]
        cers.setdefault(v["ecriture"], []).append(cer)
        L.append(f"| {v['fichier']} | {v['ecriture']} | {v['etiquette']} | {r.etiquette} | {r.etape} | "
                 f"{'oui' if r.a_revoir else 'non'} | {100 * cer:.0f} % | {r.confiance_ocr:.0f} | {parfait.etiquette} |")
        lus.append(f"- **{v['fichier']}** : {' / '.join(r.texte_lu.splitlines())}")
    L += ["", f"Étiquette correcte : {ok}/{len(verites)} avec l'OCR, {ok_parfait}/{len(verites)} sur le texte parfait.",
          "CER moyen : " + ", ".join(f"{k} {100 * sum(c) / len(c):.0f} %" for k, c in cers.items()) + ".",
          "", "## Texte lu", "", *lus, ""]
    (RACINE / "reports" / "resultats_images.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
