"""Lecture du texte d'une image avec Tesseract (français et arabe)."""
import io
import os
from dataclasses import dataclass

import pytesseract
from PIL import Image, ImageOps

LANGUES = os.getenv("OCR_LANGUES", "fra+ara")
CONFIANCE_MIN = float(os.getenv("OCR_CONFIANCE_MIN", "60"))
Image.MAX_IMAGE_PIXELS = 25_000_000  # protège contre les images géantes


@dataclass
class Lecture:
    texte: str
    confiance: float  # moyenne Tesseract, de 0 à 100


def preparer(image: Image.Image) -> Image.Image:
    img = ImageOps.exif_transpose(image).convert("L")
    if img.width < 1400:
        k = 1400 / img.width
        img = img.resize((1400, round(img.height * k)), Image.Resampling.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=1)
    # Tesseract préfère un texte foncé sur fond clair.
    if sum(i * n for i, n in enumerate(img.histogram())) / (img.width * img.height) < 110:
        img = ImageOps.invert(img)
    return img


def lire(contenu: bytes) -> Lecture:
    with Image.open(io.BytesIO(contenu)) as image:
        d = pytesseract.image_to_data(preparer(image), lang=LANGUES, config="--psm 6",
                                      output_type=pytesseract.Output.DICT, timeout=20)
    lignes, confs = {}, []
    for i, mot in enumerate(d["text"]):
        conf = float(d["conf"][i])
        if mot.strip() and conf >= 30:  # les fragments sous 30 sont presque toujours du bruit
            lignes.setdefault((d["block_num"][i], d["par_num"][i], d["line_num"][i]), []).append(mot)
            confs.append(conf)
    texte = "\n".join(" ".join(m) for m in lignes.values())
    return Lecture(texte, round(sum(confs) / len(confs), 1) if confs else 0.0)
