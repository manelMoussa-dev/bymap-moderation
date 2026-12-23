# Données

`dataset.csv` contient 365 textes **fictifs**, écrits pour ce test avec l'aide d'un assistant d'IA (voir « Usage de l'IA » dans le rapport). Aucun texte n'est copié d'un corpus ni d'un réseau social.

## Corpus publics consultés

| Corpus | Contenu | Licence | Usage ici |
|---|---|---|---|
| [TUNIZI](https://github.com/chaymafourati/TUNIZI-Sentiment-Analysis-Tunisian-Arabizi-Dataset), Fourati et al., 2020 ([arXiv:2004.14303](https://arxiv.org/abs/2004.14303)) | 3 000 commentaires en arabizi, positifs ou négatifs | Aucune indiquée dans le dépôt ; « unknown » sur Hugging Face | Contrôle externe |
| [T-HSAB](https://github.com/Hala-Mulki/T-HSAB-A-Tunisian-Hate-Speech-and-Abusive-Dataset), Haddad et al., 2019 ([doi:10.1007/978-3-030-32959-4_18](https://doi.org/10.1007/978-3-030-32959-4_18)) | 6 024 commentaires en lettres arabes : normal, abusif, haineux | Aucune indiquée dans le dépôt | Contrôle externe |

Sans licence claire, ces textes ne sont **ni redistribués, ni utilisés pour l'entraînement**. `scripts/controle_externe.py` les télécharge dans `data/externe/`, ignoré par Git, et n'écrit que des chiffres agrégés. Un usage au-delà de ce contrôle demanderait l'accord des auteurs. Aucun des deux ne contient de classe arnaque ou spam.
