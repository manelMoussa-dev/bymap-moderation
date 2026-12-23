"""Contrôle le jeu de test et affiche sa répartition."""
import re
import sys
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.modele import CLASSES, charger
from app.normalisation import TEL, URL, normaliser

if __name__ == "__main__":
    d = charger()
    erreurs = []
    if len(set(d["id"])) != len(d["id"]):
        erreurs.append("identifiants en double")
    if len({normaliser(t) for t in d["texte"]}) != len(d["texte"]):
        erreurs.append("textes en double")
    if set(d["etiquette"]) != set(CLASSES):
        erreurs.append("étiquettes inattendues")
    for i, t in zip(d["id"], d["texte"]):
        if any(not re.search(r"\.example(/|$)", u) for u in URL.findall(t)):
            erreurs.append(f"{i} : lien hors du domaine réservé .example")
        if any(not n.startswith("00") for n in TEL.findall(t)):
            erreurs.append(f"{i} : numéro qui pourrait être réel")
    # Deux textes proches doivent partager le même groupe, sinon fuite entre plis.
    s = cosine_similarity(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit_transform(
        [normaliser(t) for t in d["texte"]]))
    for a in range(len(s)):
        for b in range(a):
            if s[a, b] > 0.6 and d["groupe"][a] != d["groupe"][b]:
                erreurs.append(f"{d['id'][a]} et {d['id'][b]} se ressemblent ({s[a, b]:.2f}) mais n'ont pas le même groupe")
    n = Counter(zip(d["etiquette"], d["ecriture"]))
    ecritures = ["fr", "arabe", "arabizi", "anglais"]
    print("| Classe | " + " | ".join(ecritures) + " | Total |\n|---|" + "---:|" * 5)
    for c in CLASSES:
        v = [n[c, e] for e in ecritures]
        print(f"| {c} | " + " | ".join(map(str, v)) + f" | {sum(v)} |")
    print(f"\nTotal : {len(d['id'])} textes, dont {sum(d['cas'] == 'limite')} cas limites ; "
          f"{sum(d['relu_par_humain'] == 'oui')} relus par un humain.")
    print("\n".join(erreurs) or "Contrôles : aucun problème.")
    sys.exit(bool(erreurs))
