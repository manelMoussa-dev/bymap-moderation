# Résultats (fichier généré par `python -m scripts.evaluer`)

| Écriture | n | F1 macro | Faux positifs (IC 95 %) | Acceptables bloqués sans humain | Abus publiés sans humain | Revue humaine |
|---|---:|---:|---:|---:|---:|---:|
| **Global** | 365 | 0.73 | 33/125 = 26 % (19 %–35 %) | 6/125 | 2/240 | 64 % |
| fr | 115 | 0.73 | 13/40 = 32 % (20 %–48 %) | 3/40 | 1/75 | 64 % |
| arabe | 115 | 0.72 | 9/40 = 22 % (12 %–38 %) | 2/40 | 1/75 | 61 % |
| arabizi | 115 | 0.76 | 9/40 = 22 % (12 %–38 %) | 1/40 | 0/75 | 64 % |
| anglais | 20 | 0.55 | 2/5 = 40 % (12 %–77 %) | 0/5 | 0/15 | 70 % |

| Variante | F1 macro | Faux positifs |
|---|---:|---:|
| regles seules | 0.45 | 0 % |
| modele seul, mots | 0.64 | 34 % |
| modele seul, caracteres+mots | 0.71 | 26 % |
| modele seul, caracteres (retenu) | 0.67 | 26 % |
| cascade | 0.73 | 26 % |

| Étape | Textes | Étiquette correcte |
|---|---:|---:|
| regles | 63 | 100 % |
| modele | 70 | 86 % |
| revue_humaine | 232 | 61 % |

| Classe | Précision | Rappel | F1 |
|---|---:|---:|---:|
| acceptable | 0.68 | 0.74 | 0.70 |
| arnaque | 0.74 | 0.81 | 0.77 |
| haineux | 0.68 | 0.60 | 0.64 |
| spam | 0.84 | 0.74 | 0.79 |

| Cas | n | F1 macro | Revue humaine |
|---|---:|---:|---:|
| typique | 253 | 0.76 | 57 % |
| limite | 112 | 0.62 | 78 % |

Cinq autres graines (0 à 4), moyenne ± écart type : f1_macro 0.70 ± 0.01 ; taux_faux_positifs 0.32 ± 0.02 ; taux_bloques_auto 0.05 ± 0.02 ; taux_abus_acceptes_auto 0.01 ± 0.01 ; taux_revue 0.65 ± 0.03.

Seuils par pli : [{'accepter': 0.95, 'bloquer': 0.6}, {'accepter': 0.95, 'bloquer': 0.56}, {'accepter': 0.95, 'bloquer': 0.55}, {'accepter': 0.6, 'bloquer': 0.63}, {'accepter': 0.68, 'bloquer': 0.59}]

Détection de l'écriture : 99 % de réponses correctes.
