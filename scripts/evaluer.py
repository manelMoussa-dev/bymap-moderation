"""Évaluation reproductible : validation croisée imbriquée, groupée et stratifiée.

Chaque texte est jugé par un modèle et des seuils qui n'ont jamais vu son groupe.
Écrit reports/resultats.json, resultats.md, predictions.csv et matrice_confusion.png.
"""
import csv
import json

import matplotlib
import numpy as np
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from app import regles
from app.cascade import Cascade
from app.modele import CLASSES, GRAINE, RACINE, charger, creer_pipeline, decoupage, entrainer
from app.normalisation import detecter_ecriture, pour_modele

SORTIE = RACINE / "reports"
ECRITURES = ["fr", "arabe", "arabizi", "anglais"]


def f1(y, p):
    return float(f1_score(y.astype(str), p.astype(str), labels=CLASSES, average="macro", zero_division=0))


def wilson(k, n, z=1.96):
    if not n:
        return [0.0, 1.0]
    p, d = k / n, 1 + z * z / n
    c, m = (p + z * z / (2 * n)) / d, z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(max(0, c - m)), float(min(1, c + m))]


def hors_pli(d, graine):
    """Décisions de la cascade et du modèle seul, texte par texte, hors de leur pli."""
    n = len(d["texte"])
    decisions, modele_seul, seuils = [None] * n, np.empty(n, object), []
    strates = d["etiquette"].astype(str)
    for app, test in decoupage(graine=graine).split(d["texte"], strates, d["groupe"]):
        m = entrainer(d["texte"][app], d["etiquette"][app], d["groupe"][app])
        cascade = Cascade(**m)
        seuils.append(m["seuils"])
        for i in test:
            decisions[i] = cascade.decider(d["texte"][i])
            modele_seul[i] = m["pipeline"].predict([pour_modele(d["texte"][i])])[0]
    return decisions, modele_seul, seuils


def mesures(y, decisions, masque):
    et = np.array([x.etiquette for x in decisions], object)
    revue = np.array([x.a_revoir for x in decisions])
    bon, mauvais = masque & (y == "acceptable"), masque & (y != "acceptable")
    fp, fp_auto = int((et[bon] != "acceptable").sum()), int(((et != "acceptable") & ~revue)[bon].sum())
    manques = int(((et == "acceptable") & ~revue)[mauvais].sum())
    auto = masque & ~revue
    return {
        "n": int(masque.sum()), "f1_macro": f1(y[masque], et[masque]),
        "acceptables": int(bon.sum()),
        "faux_positifs": fp, "taux_faux_positifs": fp / bon.sum(), "ic95": wilson(fp, int(bon.sum())),
        "bloques_auto": fp_auto, "taux_bloques_auto": fp_auto / bon.sum(), "ic95_auto": wilson(fp_auto, int(bon.sum())),
        "abus": int(mauvais.sum()), "abus_acceptes_auto": manques, "taux_abus_acceptes_auto": manques / mauvais.sum(),
        "revue": int(revue[masque].sum()), "taux_revue": float(revue[masque].mean()),
        "exactitude_auto": float((et == y)[auto].mean()) if auto.any() else None,
    }


def figure(cm):
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.imshow(cm, cmap="Blues")
    for (i, j), v in np.ndenumerate(cm):
        ax.text(j, i, v, ha="center", va="center", color="white" if v > cm.max() * 0.55 else "#222")
    ax.set_xticks(range(4), CLASSES)
    ax.set_yticks(range(4), CLASSES)
    ax.set_xlabel("Étiquette prédite")
    ax.set_ylabel("Étiquette annotée")
    ax.set_title("Cascade, prédictions hors pli", fontsize=11)
    ax.spines[:].set_visible(False)
    fig.tight_layout()
    fig.savefig(SORTIE / "matrice_confusion.png", dpi=150)


if __name__ == "__main__":
    SORTIE.mkdir(exist_ok=True)
    d = charger()
    y, tous = d["etiquette"], np.ones(len(d["texte"]), bool)
    decisions, modele_seul, seuils = hors_pli(d, GRAINE)
    et = np.array([x.etiquette for x in decisions], object)
    bon = y == "acceptable"

    seules = np.array([regles.appliquer(t).etiquette or "acceptable" for t in d["texte"]], object)
    comparaison = {"regles seules": seules}
    for v, nom in (("mots", "modele seul, mots"), ("caracteres+mots", "modele seul, caracteres+mots")):
        p = np.empty(len(y), object)
        for a, b in decoupage().split(d["texte"], y.astype(str), d["groupe"]):
            x = np.array([pour_modele(t) for t in d["texte"]], object)
            p[b] = creer_pipeline(v).fit(x[a], y[a].astype(str)).predict(x[b])
        comparaison[nom] = p
    comparaison["modele seul, caracteres (retenu)"] = modele_seul
    comparaison["cascade"] = et

    cm = confusion_matrix(y.astype(str), et.astype(str), labels=CLASSES)
    figure(cm)
    p, r, f, _ = precision_recall_fscore_support(y.astype(str), et.astype(str), labels=CLASSES)
    stabilite = [mesures(y, hors_pli(d, g)[0], tous) for g in range(5)]
    res = {
        "graine": GRAINE,
        "global": mesures(y, decisions, tous),
        "par_ecriture": {e: mesures(y, decisions, d["ecriture"] == e) for e in ECRITURES},
        "par_cas": {c: mesures(y, decisions, d["cas"] == c) for c in ("typique", "limite")},
        "par_classe": {c: {"precision": float(p[i]), "rappel": float(r[i]), "f1": float(f[i])} for i, c in enumerate(CLASSES)},
        "comparaison": {k: {"f1_macro": f1(y, v), "faux_positifs": float((v[bon] != "acceptable").mean())} for k, v in comparaison.items()},
        "etapes": {s: {"n": sum(x.etape == s for x in decisions),
                       "exactitude": float(np.mean([x.etiquette == v for x, v in zip(decisions, y) if x.etape == s]))}
                   for s in ("regles", "modele", "revue_humaine")},
        "matrice_confusion": {"classes": CLASSES, "valeurs": cm.tolist()},
        "seuils_par_pli": seuils,
        "autres_graines": {k: [float(np.mean([m[k] for m in stabilite])), float(np.std([m[k] for m in stabilite]))]
                           for k in ("f1_macro", "taux_faux_positifs", "taux_bloques_auto", "taux_abus_acceptes_auto", "taux_revue")},
        "detection_ecriture": float(np.mean([detecter_ecriture(t) == e for t, e in zip(d["texte"], d["ecriture"])])),
    }
    (SORTIE / "resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    with open(SORTIE / "predictions.csv", "w", encoding="utf-8", newline="") as fic:
        w = csv.writer(fic, lineterminator="\n")
        w.writerow(["id", "ecriture", "cas", "annotee", "predite", "score", "etape", "a_revoir", "texte"])
        for i, x in enumerate(decisions):
            w.writerow([d["id"][i], d["ecriture"][i], d["cas"][i], y[i], x.etiquette, x.score, x.etape, x.a_revoir, d["texte"][i]])

    pc = lambda v: f"{100 * v:.0f} %"
    L = ["# Résultats (fichier généré par `python -m scripts.evaluer`)", "",
         "| Écriture | n | F1 macro | Faux positifs (IC 95 %) | Acceptables bloqués sans humain | Abus publiés sans humain | Revue humaine |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for nom, m in [("**Global**", res["global"]), *res["par_ecriture"].items()]:
        L.append(f"| {nom} | {m['n']} | {m['f1_macro']:.2f} | {m['faux_positifs']}/{m['acceptables']} = {pc(m['taux_faux_positifs'])} "
                 f"({pc(m['ic95'][0])}–{pc(m['ic95'][1])}) | {m['bloques_auto']}/{m['acceptables']} | "
                 f"{m['abus_acceptes_auto']}/{m['abus']} | {pc(m['taux_revue'])} |")
    L += ["", "| Variante | F1 macro | Faux positifs |", "|---|---:|---:|"]
    L += [f"| {k} | {v['f1_macro']:.2f} | {pc(v['faux_positifs'])} |" for k, v in res["comparaison"].items()]
    L += ["", "| Étape | Textes | Étiquette correcte |", "|---|---:|---:|"]
    L += [f"| {k} | {v['n']} | {pc(v['exactitude'])} |" for k, v in res["etapes"].items()]
    L += ["", "| Classe | Précision | Rappel | F1 |", "|---|---:|---:|---:|"]
    L += [f"| {k} | {v['precision']:.2f} | {v['rappel']:.2f} | {v['f1']:.2f} |" for k, v in res["par_classe"].items()]
    L += ["", "| Cas | n | F1 macro | Revue humaine |", "|---|---:|---:|---:|"]
    L += [f"| {k} | {v['n']} | {v['f1_macro']:.2f} | {pc(v['taux_revue'])} |" for k, v in res["par_cas"].items()]
    g = res["autres_graines"]
    L += ["", "Cinq autres graines (0 à 4), moyenne ± écart type : " + " ; ".join(f"{k} {a:.2f} ± {b:.2f}" for k, (a, b) in g.items()) + ".",
          "", f"Seuils par pli : {seuils}", "", f"Détection de l'écriture : {pc(res['detection_ecriture'])} de réponses correctes.", ""]
    (SORTIE / "resultats.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
