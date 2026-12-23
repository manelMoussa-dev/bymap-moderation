# Mini service de modération multilingue

Test de sélection PFE 2027 ByMap, sujet IA-01. Le service classe un texte court (français, arabe, derja, arabizi, anglais) en `acceptable`, `haineux`, `arnaque` ou `spam`, et passe la main à un humain quand il doute. Il lit aussi le texte des images.

```
texte ──> règles ──> modèle TF-IDF + régression logistique ──> revue humaine
            │ règle forte        │ confiance suffisante           │ doute ou signal
image ─OCR─┘
```

| Document | Contenu |
|---|---|
| [RAPPORT.md](RAPPORT.md) | Choix, résultats, 10 erreurs, limites, usage de l'IA |
| [GUIDE_ANNOTATION.md](GUIDE_ANNOTATION.md) | Définitions, cas limites, répartition |
| [data/README.md](data/README.md) | Origine et licences des données |
| [reports/](reports/) | Chiffres générés par les scripts |

## Lancer

Il faut Python 3.12 ou plus récent, et Tesseract avec le français et l'arabe pour les images.

```bash
sudo apt install tesseract-ocr tesseract-ocr-fra tesseract-ocr-ara   # Debian, Ubuntu
python -m venv .venv && source .venv/bin/activate                    # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m scripts.entrainer
uvicorn app.main:app
```

Documentation interactive : <http://127.0.0.1:8000/docs>. Sous Windows, installez Tesseract avec ces deux langues et ajoutez-le au `PATH`.

```bash
curl -X POST http://127.0.0.1:8000/moderate/text -H "Content-Type: application/json" \
     -d '{"texte": "Envoyez un mandat au 00 000 999"}'
```
```json
{"etiquette": "arnaque", "score": 0.95, "etape": "regles",
 "raison": "Demande d'envoi d'argent avec numéro ou faux gain", "a_revoir": false, "ecriture": "fr"}
```
```bash
curl -X POST http://127.0.0.1:8000/moderate/image -F "fichier=@images/08_sms_cadeau.png"
```

`etape` vaut `regles`, `modele` ou `revue_humaine`. Avec `a_revoir: true`, l'étiquette est une simple suggestion.

### Docker

```bash
docker build -t moderation . && docker run --rm -p 8000:8000 moderation
```

## Reproduire les chiffres

```bash
python -m scripts.verifier_donnees    # contrôles et répartition
python -m scripts.evaluer             # F1, faux positifs, matrice (graine 42, environ 1 à 2 min)
python -m scripts.evaluer_images      # OCR + cascade sur 14 images
python -m scripts.controle_externe    # TUNIZI et T-HSAB, téléchargés à la volée (Internet requis)
python -m scripts.latence
pytest
```

Lancez `scripts.entrainer` avant `evaluer_images`, `controle_externe` et `latence`. Les textes sont évalués par validation croisée. Les images, le contrôle externe et l'API utilisent le modèle final.

## Organisation

```
app/      normalisation, regles, modele, cascade, ocr, main (API)
data/     dataset.csv
scripts/  entraînement, contrôles, évaluations, création des images
images/   14 images fictives et leur vérité terrain
tests/    règles, seuils, découpage, API, OCR
```

Le service n'a besoin d'aucun secret. `.env.example` liste deux variables d'environnement facultatives pour l'OCR.
