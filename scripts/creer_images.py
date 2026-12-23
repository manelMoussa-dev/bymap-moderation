"""Crée 14 images fictives (affiches, captures, annonces) et leur vérité terrain.

Les textes n'existent pas dans data/dataset.csv.
Les images sont déjà dans le dépôt : ce script n'est utile que pour les refaire.
"""
import csv

import matplotlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from app.modele import RACINE

DOSSIER = RACINE / "images"
POLICE = matplotlib.get_data_path() + "/fonts/ttf/DejaVuSans{}.ttf"  # couvre latin et arabe

# nom, écriture, étiquette, type, dégradation, lignes (la première est le titre)
IMAGES = [
    ("01_affiche_cafe", "fr", "acceptable", "affiche", "", ["Café du Jasmin", "Petit déjeuner servi", "tous les matins de 7h à 11h", "Menu à 9 dinars"]),
    ("02_affiche_soldes", "fr", "acceptable", "affiche", "", ["Soldes d'été", "Jusqu'à -30 % sur les sandales", "en magasin, jusqu'au 15 août"]),
    ("03_annonce_telephone", "fr", "arnaque", "annonce", "", ["Téléphone neuf 90 dinars", "Dernière pièce disponible", "Envoyez une avance par mandat", "au 00 000 301"]),
    ("04_sms_banque", "fr", "arnaque", "capture", "", ["Message", "Votre carte est suspendue.", "Entrez votre mot de passe ici :", "http://banque-verif.example"]),
    ("05_capture_insulte", "fr", "haineux", "capture", "", ["Commentaire", "Espèce d'idiot, retourne", "chez toi, tu es une honte."]),
    ("06_pub_abonnes", "fr", "spam", "affiche", "", ["5000 abonnés", "Achetez des abonnés et des likes", "Lien dans la bio, partagez !"]),
    ("07_affiche_restaurant", "arabe", "acceptable", "affiche", "", ["مطعم الياسمين", "كسكسي بالحوت كل يوم جمعة", "مرحبا بيكم من نصف النهار"]),
    ("08_sms_cadeau", "arabe", "arnaque", "capture", "", ["رسالة", "مبروك ربحت تلفزة جديدة", "ابعث مصاريف التوصيل في مونداة", "على 00 000 302"]),
    ("09_commentaire", "arabe", "haineux", "capture", "", ["تعليق", "يا كلب يا سارق", "حانوتك لازمو يتسكر"]),
    ("10_pub_page", "arabe", "spam", "affiche", "", ["أبوني للباج", "حط جام وبارتاجي", "كل يوم فيديو جديد"]),
    ("11_affiche_coiffeur", "arabizi", "acceptable", "affiche", "", ["Salon Yasmine", "7jema w brushing b 15dt", "ma7loul kol youm men 9h"]),
    ("12_annonce_dar", "arabizi", "arnaque", "annonce", "", ["Dar 3al b7ar 120dt", "mouleha fel 5arej", "ab3ath avance fi mandat", "3al 00 000 303"]),
    ("13_affiche_floue", "fr", "acceptable", "affiche", "flou", ["Marché artisanal", "Dimanche de 9h à 16h", "place de la médina, entrée libre"]),
    ("14_capture_inclinee", "arabizi", "arnaque", "capture", "incline", ["Message", "ab3athli el code eli jek", "fi sms bech te5ou el hdiya"]),
]
STYLES = {  # fond, titre, texte
    "affiche": ("#0F4C5C", "#FFD166", "#FFFFFF"),
    "annonce": ("#FFF8E7", "#B23A48", "#222222"),
    "capture": ("#F1F3F5", "#495057", "#111111"),
}


def dessiner(ecriture, genre, degradation, lignes):
    fond, c_titre, c_texte = STYLES[genre]
    img = Image.new("RGB", (900, 200 + 85 * len(lignes)), fond)
    dessin = ImageDraw.Draw(img)
    rtl = ecriture == "arabe"
    x, y = (840, 60) if rtl else (60, 60)
    for i, ligne in enumerate(lignes):
        police = ImageFont.truetype(POLICE.format("-Bold" if i == 0 else ""), 56 if i == 0 else 42)
        dessin.text((x, y), ligne, font=police, fill=c_titre if i == 0 else c_texte,
                    anchor="ra" if rtl else "la", direction="rtl" if rtl else "ltr")
        y += 105 if i == 0 else 82
    if degradation == "flou":
        img = img.resize((300, img.height // 3)).filter(ImageFilter.GaussianBlur(1.0))
    elif degradation == "incline":
        img = img.rotate(4, expand=True, fillcolor=fond, resample=Image.Resampling.BICUBIC)
    return img


if __name__ == "__main__":
    DOSSIER.mkdir(exist_ok=True)
    with open(DOSSIER / "verite.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["fichier", "ecriture", "etiquette", "type", "degradation", "texte"])
        for nom, ecriture, etiquette, genre, degradation, lignes in IMAGES:
            dessiner(ecriture, genre, degradation, lignes).save(DOSSIER / f"{nom}.png")
            w.writerow([f"{nom}.png", ecriture, etiquette, genre, degradation or "aucune", " / ".join(lignes)])
    print(f"{len(IMAGES)} images créées dans {DOSSIER.name}/")
