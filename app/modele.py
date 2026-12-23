"""Étape 2 : TF-IDF et régression logistique, avec seuils appris par validation croisée."""
import csv
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import FeatureUnion, Pipeline

from .normalisation import pour_modele

GRAINE = 42
CLASSES = ["acceptable", "arnaque", "haineux", "spam"]  # ordre alphabétique, celui de sklearn
RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data" / "dataset.csv"
FICHIER_MODELE = RACINE / "models" / "modele.joblib"
REPETITIONS = 5
ERREUR_MAX = 0.10  # erreur tolérée parmi les décisions automatiques (voir le rapport)


def charger(chemin: Path = DONNEES) -> dict[str, np.ndarray]:
    with open(chemin, encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    return {c: np.array([l[c] for l in lignes], dtype=object) for c in lignes[0]}


def creer_pipeline(variante: str = "caracteres") -> Pipeline:
    car = ("car", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2))
    mots = ("mots", TfidfVectorizer(token_pattern=r"(?u)\b\w+\b", ngram_range=(1, 2), sublinear_tf=True))
    blocs = {"caracteres+mots": [car, mots], "caracteres": [car], "mots": [mots]}[variante]
    return Pipeline([
        ("tfidf", FeatureUnion(blocs)),
        ("clf", LogisticRegression(C=10, class_weight="balanced", max_iter=2000, random_state=GRAINE)),
    ])


def decoupage(k: int = 5, graine: int = GRAINE) -> StratifiedGroupKFold:
    return StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=graine)


def choisir_seuils(probas: np.ndarray, vrais: np.ndarray, erreur_max: float = ERREUR_MAX) -> dict[str, float]:
    """Plus petit seuil dont le taux d'erreur automatique reste sous erreur_max.

    Deux seuils, car les deux risques diffèrent : accepter à tort (arnaque publiée)
    et bloquer à tort (message légitime supprimé).
    """
    pred, conf = np.array(CLASSES, dtype=object)[probas.argmax(1)], probas.max(1)
    seuils = {}
    for nom, masque, faux in (
        ("accepter", pred == "acceptable", vrais != "acceptable"),
        ("bloquer", pred != "acceptable", pred != vrais),
    ):
        seuils[nom] = 0.95
        for s in np.round(np.arange(0.30, 0.951, 0.01), 2):
            retenus = masque & (conf >= s)
            if retenus.sum() >= 5 and faux[retenus].mean() <= erreur_max:
                seuils[nom] = float(s)
                break
    return seuils


def entrainer(textes, etiquettes, groupes, variante: str = "caracteres") -> dict:
    """Seuils réglés sur des prédictions hors pli internes, puis modèle réappris sur tout."""
    x = [pour_modele(t) for t in textes]
    y = np.asarray(etiquettes, dtype=object)
    # Moyenne de plusieurs découpages : un seul donne des seuils trop instables sur si peu de textes.
    probas = np.mean([
        cross_val_predict(creer_pipeline(variante), x, y.astype(str), groups=groupes,
                          cv=decoupage(graine=GRAINE + r), method="predict_proba")
        for r in range(REPETITIONS)
    ], axis=0)
    pipeline = creer_pipeline(variante).fit(x, y.astype(str))
    return {"pipeline": pipeline, "seuils": choisir_seuils(probas, y)}
