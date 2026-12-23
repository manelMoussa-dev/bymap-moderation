import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import main, ocr, regles
from app.cascade import Cascade
from app.modele import CLASSES, RACINE, charger, choisir_seuils, decoupage, entrainer
from app.normalisation import detecter_ecriture, normaliser, pour_modele


@pytest.fixture(scope="session")
def cascade():
    d = charger()
    return Cascade(**entrainer(d["texte"], d["etiquette"], d["groupe"]))


@pytest.fixture(scope="session")
def client(cascade, tmp_path_factory):
    import joblib
    f = tmp_path_factory.mktemp("m") / "modele.joblib"
    joblib.dump({"pipeline": cascade.pipeline, "seuils": cascade.seuils}, f)
    main.FICHIER_MODELE = f
    with TestClient(main.app) as c:
        yield c


def test_normalisation():
    assert normaliser("  BARCHAAAA  أهلا ") == "barchaa اهلا"
    assert "zztel" in pour_modele("appelle le +216 00 000 999")
    assert "zzurl" in pour_modele("voir http://a.example/x")


@pytest.mark.parametrize("texte,attendu", [
    ("Où est la gare ?", "fr"), ("وين المحطة", "arabe"),
    ("chkoun ya3ref win el gare", "arabizi"), ("Where is the station?", "anglais"),
])
def test_ecriture(texte, attendu):
    assert detecter_ecriture(texte) == attendu


@pytest.mark.parametrize("texte,attendu", [
    ("Envoyez un mandat au 00 000 999", "arnaque"),
    ("ab3athli el code eli wsellek", "arnaque"),
    ("ya kalb", "haineux"),
    ("dha3 kelb sghir fel 7ouma", None),  # annonce d'animal perdu
    ("Ne donnez jamais votre mot de passe", None),  # prévention
    ("Paiement par D17 possible, tél. 00 000 999", None),  # commerçant légitime
    ("Payez vos frais sur https://www.poste.tn", None),  # site officiel
])
def test_regles(texte, attendu):
    assert regles.appliquer(texte).etiquette == attendu


def test_signal_empeche_acceptation(cascade):
    class ToujoursAcceptable:
        def predict_proba(self, x): return np.array([[0.99, 0.0, 0.01, 0.0]])
        def __getitem__(self, _): return cascade.pipeline["tfidf"]
    d = Cascade(ToujoursAcceptable(), {"accepter": 0.5, "bloquer": 0.5}).decider("Frais à régler, virement accepté : versez avance")
    assert d.a_revoir and d.etape == "revue_humaine"


def test_texte_inconnu_va_en_revue(cascade):
    assert cascade.decider("⚙️ ✦").a_revoir


def test_seuils_respectent_erreur_max():
    probas = np.array([[0.9, 0.1, 0, 0]] * 9 + [[0.5, 0.4, 0.1, 0]] * 5)
    vrais = np.array(["acceptable"] * 9 + ["arnaque"] * 5, dtype=object)
    assert choisir_seuils(probas, vrais)["accepter"] > 0.5


def test_aucun_groupe_partage_entre_plis():
    d = charger()
    for a, b in decoupage().split(d["texte"], d["etiquette"].astype(str), d["groupe"]):
        assert not set(d["groupe"][a]) & set(d["groupe"][b])


def test_api_texte(client):
    r = client.post("/moderate/text", json={"texte": "Envoyez un mandat au 00 000 999"})
    assert r.status_code == 200
    assert r.json() == {"etiquette": "arnaque", "score": 0.95, "etape": "regles", "a_revoir": False,
                        "raison": "Demande d'envoi d'argent avec numéro ou faux gain", "ecriture": "fr"}


@pytest.mark.parametrize("corps", [{}, {"texte": "   "}, {"texte": "a" * 2001}])
def test_api_refuse_entree_invalide(client, corps):
    assert client.post("/moderate/text", json=corps).status_code == 422


def test_api_image(client):
    contenu = (RACINE / "images" / "03_annonce_telephone.png").read_bytes()
    r = client.post("/moderate/image", files={"fichier": ("a.png", contenu, "image/png")})
    assert r.status_code == 200 and r.json()["etiquette"] == "arnaque"
    assert "mandat" in r.json()["texte_lu"]


def test_api_image_illisible(client):
    assert client.post("/moderate/image", files={"fichier": ("a.png", b"non", "image/png")}).status_code == 415


def test_ocr_peu_fiable_va_en_revue(cascade, monkeypatch):
    monkeypatch.setattr(ocr, "lire", lambda _: ocr.Lecture("ya kalb", 40.0))
    assert main.moderer_image(cascade, b"").a_revoir
    monkeypatch.setattr(ocr, "lire", lambda _: ocr.Lecture("", 0.0))
    assert main.moderer_image(cascade, b"").etiquette is None
