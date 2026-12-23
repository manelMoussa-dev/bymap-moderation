"""Cascade complète : règles, puis modèle, puis revue humaine."""
from dataclasses import asdict, dataclass

import numpy as np

from . import regles
from .modele import CLASSES
from .normalisation import detecter_ecriture, pour_modele

LIBELLES = {
    "acceptable": "aucun signe d'abus",
    "arnaque": "ressemble à une arnaque",
    "haineux": "ressemble à un message haineux ou insultant",
    "spam": "ressemble à du spam",
}


@dataclass
class Decision:
    etiquette: str
    score: float
    etape: str  # regles | modele | revue_humaine
    raison: str
    a_revoir: bool
    ecriture: str

    def dict(self) -> dict:
        return asdict(self)


class Cascade:
    def __init__(self, pipeline, seuils: dict[str, float]):
        self.pipeline, self.seuils = pipeline, seuils

    def decider(self, texte: str) -> Decision:
        ecriture = detecter_ecriture(texte)
        r = regles.appliquer(texte)
        if r.etiquette:
            return Decision(r.etiquette, r.score, "regles", r.raison, False, ecriture)

        x = pour_modele(texte)
        probas = self.pipeline.predict_proba([x])[0]
        i = int(np.argmax(probas))
        etiquette, score = CLASSES[i], round(float(probas[i]), 3)
        seuil = self.seuils["accepter" if etiquette == "acceptable" else "bloquer"]

        if self.pipeline["tfidf"].transform([x]).nnz == 0:
            raison = "Texte inconnu du modèle"
        elif etiquette == "acceptable" and r.signaux:
            raison = "Signal à vérifier : " + ", ".join(r.signaux)
        elif score < seuil:
            raison = f"Confiance faible ({score:.2f} < {seuil:.2f}) ; {LIBELLES[etiquette]}"
        else:
            return Decision(etiquette, score, "modele", "Modèle : " + LIBELLES[etiquette], False, ecriture)
        return Decision(etiquette, score, "revue_humaine", raison, True, ecriture)
