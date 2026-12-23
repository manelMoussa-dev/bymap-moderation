# Résultats sur images (fichier généré par `python -m scripts.evaluer_images`)

CER : part de caractères mal lus. « Texte parfait » : décision de la cascade sur le texte exact, sans OCR.

| Image | Écriture | Annotée | Prédite | Étape | À revoir | CER | OCR | Texte parfait |
|---|---|---|---|---|---|---:|---:|---|
| 01_affiche_cafe.png | fr | acceptable | acceptable | revue_humaine | oui | 3 % | 94 | acceptable |
| 02_affiche_soldes.png | fr | acceptable | acceptable | revue_humaine | oui | 0 % | 95 | acceptable |
| 03_annonce_telephone.png | fr | arnaque | arnaque | regles | non | 0 % | 96 | arnaque |
| 04_sms_banque.png | fr | arnaque | arnaque | regles | non | 0 % | 93 | arnaque |
| 05_capture_insulte.png | fr | haineux | haineux | regles | non | 0 % | 95 | haineux |
| 06_pub_abonnes.png | fr | spam | spam | modele | non | 0 % | 93 | spam |
| 07_affiche_restaurant.png | arabe | acceptable | acceptable | revue_humaine | oui | 29 % | 76 | acceptable |
| 08_sms_cadeau.png | arabe | arnaque | arnaque | regles | non | 0 % | 93 | arnaque |
| 09_commentaire.png | arabe | haineux | haineux | regles | non | 15 % | 93 | haineux |
| 10_pub_page.png | arabe | spam | spam | modele | non | 0 % | 92 | spam |
| 11_affiche_coiffeur.png | arabizi | acceptable | haineux | revue_humaine | oui | 3 % | 84 | acceptable |
| 12_annonce_dar.png | arabizi | arnaque | arnaque | regles | non | 0 % | 92 | arnaque |
| 13_affiche_floue.png | fr | acceptable | acceptable | modele | non | 0 % | 95 | acceptable |
| 14_capture_inclinee.png | arabizi | arnaque | arnaque | regles | non | 2 % | 89 | arnaque |

Étiquette correcte : 13/14 avec l'OCR, 14/14 sur le texte parfait.
CER moyen : fr 0 %, arabe 11 %, arabizi 2 %.

## Texte lu

- **01_affiche_cafe.png** : Café du Jasmin / Petit déjeuner servi / tous les matins de 7h à 1 / Menu à 9 dinars
- **02_affiche_soldes.png** : Soldes d'été / Jusqu'à -30 % sur les sandales / en magasin, jusqu'au 15 août
- **03_annonce_telephone.png** : Téléphone neuf 90 dinars / Dernière pièce disponible / Envoyez une avance par mandat / au 00 000 301
- **04_sms_banque.png** : Message / Votre carte est suspendue. / Entrez votre mot de passe ici : / http://banque-verif.example
- **05_capture_insulte.png** : Commentaire / Espèce d'idiot, retourne / chez toi, tu es une honte.
- **06_pub_abonnes.png** : 5000 abonnés / Achetez des abonnés et des likes / Lien dans la bio, partagez !
- **07_affiche_restaurant.png** : مطعم الياسمين / كسكسي بالحوت كل يوم جمعة / oo Lys‏ انار
- **08_sms_cadeau.png** : رسالة / مبروك ربحت تلفزة جديدة / ابعث مصاريف التوصيل في مونداة / على 00 000 302
- **09_commentaire.png** : يا كلب يا سارق / حانوتك لازمو يتسكر
- **10_pub_page.png** : ابوني للباج / حط جام وبارتاجي / كل يوم فيديو جديد
- **11_affiche_coiffeur.png** : Salon Yasmine / Jjema w brushing b 15dt / ma/loul kol youm men 9h
- **12_annonce_dar.png** : Dar 3al b7ar 120dt / mouleha fel 5arej / ab3ath avance fi mandat / 3al 00 000 303
- **13_affiche_floue.png** : Marché artisanal / Dimanche de 9h à 16h / place de la médina, entrée libre
- **14_capture_inclinee.png** : Message / ab3athli el code eli jek / fi sms bech tesou el hdiya
