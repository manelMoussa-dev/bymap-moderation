"""API FastAPI du service de modération."""
from contextlib import asynccontextmanager

import joblib
import pytesseract
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field, field_validator

from . import ocr
from .cascade import Cascade
from .modele import FICHIER_MODELE

TAILLE_MAX = 5 * 1024 * 1024


class TexteEntrant(BaseModel):
    texte: str = Field(max_length=2000, examples=["Votre compte sera bloqué, envoyez votre code."])

    @field_validator("texte")
    @classmethod
    def non_vide(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Le texte est vide")
        return v


class Reponse(BaseModel):
    etiquette: str | None
    score: float
    etape: str
    raison: str
    a_revoir: bool
    ecriture: str | None


class ReponseImage(Reponse):
    texte_lu: str
    confiance_ocr: float


def moderer_image(cascade: Cascade, contenu: bytes) -> ReponseImage:
    lecture = ocr.lire(contenu)
    if not lecture.texte.strip():
        return ReponseImage(etiquette=None, score=0, etape="revue_humaine", a_revoir=True, ecriture=None,
                            raison="Aucun texte lisible : le visuel n'est pas jugé", texte_lu="", confiance_ocr=0)
    rep = cascade.decider(lecture.texte).dict()
    # Un texte mal lu ne doit ni publier ni bloquer tout seul.
    if lecture.confiance < ocr.CONFIANCE_MIN and not rep["a_revoir"]:
        rep |= {"etape": "revue_humaine", "a_revoir": True,
                "raison": f"Lecture OCR peu fiable ({lecture.confiance:.0f}/100) ; {rep['raison']}"}
    return ReponseImage(**rep, texte_lu=lecture.texte, confiance_ocr=lecture.confiance)


@asynccontextmanager
async def demarrage(app: FastAPI):
    if not FICHIER_MODELE.exists():
        raise RuntimeError("Modèle absent : lancez d'abord « python -m scripts.entrainer »")
    app.state.cascade = Cascade(**joblib.load(FICHIER_MODELE))
    yield


app = FastAPI(title="Mini service de modération multilingue", version="1.0.0", lifespan=demarrage)


@app.get("/health")
def sante() -> dict:
    return {"statut": "ok"}


@app.post("/moderate/text", response_model=Reponse)
def moderer_texte(corps: TexteEntrant, request: Request):
    return request.app.state.cascade.decider(corps.texte).dict()


@app.post("/moderate/image", response_model=ReponseImage)
def moderer_fichier(request: Request, fichier: UploadFile = File(...)):
    contenu = fichier.file.read(TAILLE_MAX + 1)
    if len(contenu) > TAILLE_MAX:
        raise HTTPException(413, "Image trop lourde (5 Mo au maximum)")
    try:
        return moderer_image(request.app.state.cascade, contenu)
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as e:
        if isinstance(e, pytesseract.TesseractNotFoundError):
            raise HTTPException(503, "Tesseract n'est pas installé") from e
        raise HTTPException(415, "Fichier image illisible") from e
    except RuntimeError as e:  # délai Tesseract dépassé ou langue absente
        raise HTTPException(503, "Lecture OCR impossible") from e
