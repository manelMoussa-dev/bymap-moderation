"""Contrôle sur de vrais commentaires tunisiens : TUNIZI (arabizi) et T-HSAB (lettres arabes).

Leurs dépôts n'indiquent aucune licence : les textes sont téléchargés à la volée dans
data/externe/ (ignoré par Git) et ne sont ni redistribués ni utilisés pour l'entraînement.
Seuls des chiffres agrégés sont écrits.
"""
import re
import urllib.parse
import urllib.request

import joblib
import numpy as np
import pandas as pd

from app import regles
from app.cascade import Cascade
from app.modele import CLASSES, FICHIER_MODELE, RACINE

BASE = "https://raw.githubusercontent.com/"
SOURCES = {  # versions figées par leur commit
    "TUNIZI-Dataset.txt": BASE + "chaymafourati/TUNIZI-Sentiment-Analysis-Tunisian-Arabizi-Dataset/"
                                 "33a341ce27d7db58198e40469f7cdc229ab3db89/TUNIZI-Dataset.txt",
    "T-HSAB.xlsx": BASE + "Hala-Mulki/T-HSAB-A-Tunisian-Hate-Speech-and-Abusive-Dataset/"
                          "307f96f123980f1a308df8435979d82e5c4a8f57/" + urllib.parse.quote("T-HSAB Corpus/T-HSAB.xlsx"),
}
DOSSIER = RACINE / "data" / "externe"


def charger_corpus():
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for nom, url in SOURCES.items():
        if not (DOSSIER / nom).exists():
            urllib.request.urlretrieve(url, DOSSIER / nom)
    lignes = (DOSSIER / "TUNIZI-Dataset.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    tunizi = [m.groups() for m in (re.match(r"\D*?(-?1);(.+)", l) for l in lignes) if m]
    t = pd.read_excel(DOSSIER / "T-HSAB.xlsx", header=None).dropna()
    yield "TUNIZI, positifs", [x for s, x in tunizi if s == "1"]
    yield "TUNIZI, négatifs", [x for s, x in tunizi if s == "-1"]
    for c, nom in (("normal", "normaux"), ("abusive", "abusifs"), ("hate", "haineux")):
        yield f"T-HSAB, {nom}", t[t[1].str.strip() == c][0].astype(str).tolist()


if __name__ == "__main__":
    cascade = Cascade(**joblib.load(FICHIER_MODELE))
    L = ["# Contrôle externe (fichier généré par `python -m scripts.controle_externe`)", "",
         "| Corpus | Textes | Prédits " + " | Prédits ".join(CLASSES) + " | Acceptés auto | Bloqués auto | dont par une règle | Revue humaine |",
         "|---|" + "---:|" * 9]
    for nom, textes in charger_corpus():
        dec = [cascade.decider(t) for t in textes]
        et, rev = np.array([x.etiquette for x in dec]), np.array([x.a_revoir for x in dec])
        regle = np.array([x.etape == "regles" for x in dec])
        pc = lambda m: f"{100 * np.mean(m):.1f} %"
        L.append(f"| {nom} | {len(dec)} | " + " | ".join(pc(et == c) for c in CLASSES) +
                 f" | {pc((et == 'acceptable') & ~rev)} | {pc((et != 'acceptable') & ~rev)} | {pc(regle)} | {pc(rev)} |")
    (RACINE / "reports" / "controle_externe.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
