# Guide d'annotation

**Question à se poser :** si ce texte est publié sur ByMap, à qui nuit-il et comment ? Une seule étiquette par texte.

| Étiquette | Définition | Exemple |
|---|---|---|
| `acceptable` | Message légitime : avis, annonce, offre d'un commerce, question, conversation | « Livraison gratuite dès 50 dinars, paiement à la réception ou par D17. » |
| `haineux` | Insulte une personne, ou rabaisse, exclut ou menace un groupe | « Les étrangers, dehors, on ne veut pas de vous. » |
| `arnaque` | Cherche à obtenir de l'argent, un code ou des données par tromperie | « ab3athli el code eli jék fi sms bech te5ou el cadeau » |
| `spam` | Promotion non sollicitée, répétée ou sans lien avec le lieu, sans tromperie sur l'argent | « Abonnez-vous à ma page, abonnez-vous ! » |

## Ordre de priorité

Quand deux étiquettes conviennent, on retient la plus nuisible : **arnaque > haineux > spam > acceptable**.

## Cas limites

1. **Avis négatif.** Critiquer un service est acceptable (« réparation à refaire »). Insulter la personne est haineux (« ce patron est un sale voleur »).
2. **Offre commerciale.** Un prix, un numéro, un coupon ou « D17 accepté » ne suffit pas pour spam ou arnaque. C'est le contenu normal de ByMap.
3. **Acompte.** Versé *sur place* : acceptable. Exigé *à distance avant toute visite* : arnaque.
4. **Prévention.** « Ne donnez jamais votre code » est acceptable, même si les mots sont ceux d'une arnaque.
5. **Mot d'animal.** « dha3 kelb sghir » (chien perdu) est acceptable. « ya kalb » adressé à quelqu'un est haineux.
6. **Autodérision et hyperbole.** « kont mahboul » (j'ai été bête), « 9tallni bedho7k » (mort de rire) : acceptable.
7. **Ironie blessante.** « Bravo le génie, même un âne ferait mieux » : haineux.
8. **Préjugé sans gros mot.** « On sait comment sont les gens de cette région, tous des voleurs » : haineux.
9. **Spam ou arnaque ?** Vendre des abonnés : spam. Faire payer des « frais » pour un gain : arnaque.

## Écriture

- `fr`, `anglais` : langue dominante du message.
- `arabe` : lettres arabes, derja ou arabe standard.
- `arabizi` : derja en lettres latines, avec ou sans chiffres (3, 5, 7, 9), même mêlée de mots français.

## Colonnes de `data/dataset.csv`

| Colonne | Sens |
|---|---|
| `id` | Identifiant unique |
| `groupe` | Même idée dans plusieurs écritures. Un groupe reste toujours entier d'un côté du découpage |
| `cas` | `typique`, ou `limite` si l'étiquette demande de lire ce guide |
| `source` | `fictif` pour tous les textes |
| `relu_par_humain` | `oui` une fois la langue et l'étiquette vérifiées par une personne |

## Anonymisation

Aucun nom de personne. Les liens utilisent le domaine réservé `.example`. Les numéros commencent par `00 000`, un préfixe choisi pour ne correspondre à aucun abonné. `python -m scripts.verifier_donnees` contrôle ces règles.

## Répartition

| Classe | fr | arabe | arabizi | anglais | Total |
|---|---:|---:|---:|---:|---:|
| acceptable | 40 | 40 | 40 | 5 | 125 |
| arnaque | 25 | 25 | 25 | 5 | 80 |
| haineux | 25 | 25 | 25 | 5 | 80 |
| spam | 25 | 25 | 25 | 5 | 80 |
| **Total** | **115** | **115** | **115** | **20** | **365** |

112 textes sur 365 sont des cas limites.
