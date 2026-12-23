"""Entraîne le modèle final sur tout le jeu et l'enregistre."""
import joblib

from app.modele import FICHIER_MODELE, charger, entrainer

if __name__ == "__main__":
    d = charger()
    m = entrainer(d["texte"], d["etiquette"], d["groupe"])
    FICHIER_MODELE.parent.mkdir(exist_ok=True)
    joblib.dump(m, FICHIER_MODELE)
    print(f"Modèle appris sur {len(d['texte'])} textes, seuils {m['seuils']} -> {FICHIER_MODELE.name}")
