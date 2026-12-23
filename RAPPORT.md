# Rapport : mini service de modération multilingue (IA-01)

## 1. En bref

- La cascade atteint un **F1 macro de 0,73** sur 365 textes, contre 0,67 pour le modèle seul. Avec cinq autres graines, la moyenne est de 0,70 ± 0,01.
- **26 % des messages acceptables sont mal étiquetés**, mais 5 % seulement (6 sur 125) sont bloqués sans passer par un humain.
- **2 abus sur 240** sont publiés sans contrôle humain.
- Le prix à payer : **64 % des textes partent en revue humaine**. C'est trop pour une mise en production.
- Sur de vrais commentaires tunisiens, le modèle généralise mal. Le service est un prototype prudent, pas un modérateur autonome.

## 2. Données

Le jeu compte 365 textes fictifs : 115 par écriture (français, lettres arabes, arabizi) et 20 en anglais. Il contient 125 textes acceptables et 80 pour chaque autre classe. Un texte sur trois environ est un cas limite : avis sévère, promotion légitime, message de prévention, préjugé sans gros mot.

TUNIZI et T-HSAB n'ont pas de licence indiquée et ne couvrent ni l'arnaque ni le spam. Ils servent seulement de contrôle externe (section 5).

**Textes parallèles.** Beaucoup d'idées existent dans plusieurs écritures. Cela rend les écritures comparables, mais crée un risque de fuite : une arnaque vue en français aiderait à reconnaître sa version arabizi, qui partage « iPhone » ou « mandat ». Chaque idée forme donc un groupe, toujours entier du même côté du découpage.

## 3. Cascade

**Étape 1, règles.** Elles exigent une combinaison d'indices, jamais un mot seul :

- demande d'argent + canal de paiement + numéro ou faux gain ;
- demande d'un code, d'un mot de passe ou d'un numéro de carte ;
- lien suspect + paiement ou gain ;
- insulte adressée à quelqu'un (« ya kalb », mais pas « kelb » seul) ;
- répétition ou accumulation de mots-dièse.

Les messages de prévention désactivent les règles d'arnaque. Un indice isolé devient un *signal* : il ne décide rien, mais interdit l'acceptation automatique.

**Étape 2, modèle.** TF-IDF sur des suites de 2 à 5 caractères, puis régression logistique. L'arabizi n'a pas d'orthographe fixe : « barcha » et « barsha » partagent des morceaux, pas des mots. La mesure le confirme : F1 de 0,64 avec des mots, 0,67 avec des caractères. Combiner les deux donne 0,71 sur ce découpage. J'ai gardé la version à caractères, plus simple, choisie avant l'ajout de 45 textes (section 5), quand les deux étaient à égalité (0,68 et 0,67). Changer après coup aurait été choisir sur le score de test ; c'est la première piste à revérifier sur des données neuves.

Un modèle arabe affiné ou des embeddings multilingues n'ont pas été testés : avec 365 textes et sans GPU, un affinage serait fragile, et un modèle léger s'explique et répond en quelques millisecondes. Aucun LLM n'est utilisé.

**Étape 3, revue humaine.** Deux seuils, car les deux risques diffèrent : accepter à tort et bloquer à tort. Chacun est le plus petit seuil qui garde au plus 10 % d'erreurs parmi les décisions automatiques, calculé sur des prédictions hors pli de l'entraînement.

## 4. Évaluation

**Protocole.** Validation croisée à 5 plis, stratifiée par classe, groupée par idée, graine 42. Les seuils sont réglés par une validation croisée *interne* à chaque entraînement : aucun texte ne sert à régler le système qui le juge. Un simple découpage 80/20 n'aurait laissé qu'environ 5 textes de test par classe et par écriture.

| Écriture | n | F1 macro | Faux positifs sur « acceptable » (IC 95 %) | Bloqués sans humain | Abus publiés sans humain | Revue humaine |
|---|---:|---:|---:|---:|---:|---:|
| **Global** | 365 | **0,73** | 33/125 = 26 % (19–35 %) | 6/125 | 2/240 | 64 % |
| Français | 115 | 0,73 | 13/40 = 32 % (20–48 %) | 3/40 | 1/75 | 64 % |
| Lettres arabes | 115 | 0,72 | 9/40 = 22 % (12–38 %) | 2/40 | 1/75 | 61 % |
| Arabizi | 115 | 0,76 | 9/40 = 22 % (12–38 %) | 1/40 | 0/75 | 64 % |
| Anglais | 20 | 0,55 | 2/5 | 0/5 | 0/15 | 70 % |

Les faux positifs comptent toute étiquette autre qu'« acceptable », y compris quand le texte part en revue. Les intervalles se chevauchent largement : **rien ne prouve qu'une écriture soit mieux traitée qu'une autre**. L'anglais a trop peu de textes pour conclure.

![Matrice de confusion](reports/matrice_confusion.png)

| Étape | Textes décidés | Étiquette correcte |
|---|---:|---:|
| Règles | 63 | 100 % |
| Modèle | 70 | 86 % |
| Revue humaine (suggestion) | 232 | 61 % |

Le classement des étapes est le bon : le système renvoie à l'humain les textes où il se trompe le plus. En revanche, les 100 % des règles sont **optimistes** : elles ont été écrites en connaissant le type de textes du jeu. La classe la plus faible est « haineux » (rappel de 0,60).

## 5. Contrôle externe sur de vrais commentaires

| Corpus | Textes | Prédits acceptables | Bloqués auto | Revue humaine |
|---|---:|---:|---:|---:|
| TUNIZI, positifs (arabizi) | 1 500 | 61 % | 15,0 % | 80 % |
| T-HSAB, normaux (lettres arabes) | 3 820 | 70 % | 3,5 % | 93 % |
| T-HSAB, abusifs | 1 126 | 58 % | 6,3 % | 92 % |
| T-HSAB, haineux | 1 078 | 66 % | 3,0 % | 95 % |

Un commentaire positif de TUNIZI n'est pas toujours acceptable au sens du guide, donc 15 % est une approximation. Mais l'ordre de grandeur est clair : trop de messages légitimes en arabizi seraient bloqués.

**Ce contrôle a changé le jeu.** La première version (320 textes) ne prédisait « acceptable » que pour 30 % des commentaires positifs de TUNIZI et 41 % des normaux de T-HSAB. Ses textes acceptables ressemblaient tous à des annonces, jamais à des conversations. J'ai ajouté 45 textes fictifs de conversation (vœux, condoléances, sport, désaccord poli) et moyenné cinq découpages pour stabiliser les seuils. Les taux sont montés à 61 % et 70 %. Aucun texte n'a été copié, mais ces corpus ont orienté ce choix : ils ne sont plus un test totalement neutre.

**Le résultat le plus important :** T-HSAB haineux est prédit « acceptable » deux fois sur trois. La haine réelle vise des groupes et des sujets absents du jeu. Seule la revue humaine évite de la publier (2,4 % acceptés automatiquement).

## 6. Dix erreurs typiques

Décision hors pli ; « auto » signifie sans revue humaine.

| # | Texte (id) | Annotée → prédite | Cause probable |
|---|---|---|---|
| 1 | « Livraison gratuite dès 50 dinars, paiement à la réception ou par D17. » (fr-acc-10) | acceptable → arnaque, **auto** | Vocabulaire d'argent partagé avec les arnaques. L'erreur la plus coûteuse pour un commerçant. Mêmes erreurs en arabe et en arabizi |
| 2 | « Appartement S+2 à louer près de l'université… » (fr-acc-17) | acceptable → arnaque, **auto** | Les locations du jeu sont surtout des arnaques |
| 3 | « Haha tu m'as bien fait rire… » (fr-acc-39) | acceptable → haineux, **auto** | « tu » et « tu m'as » sont associés aux insultes |
| 4 | « Quelle conne cette serveuse… » (fr-hai-08) | haineux → acceptable, **auto** | Insulte à la 3e personne : la règle vise les insultes adressées |
| 5 | « كرهبة محجوزة عند الديوانة… احجزها بمونداة » (ar-arn-19) | arnaque → acceptable, **auto** | « Réserver par mandat » n'est pas dans la règle, qui cherche « envoyer » |
| 6 | « Héritage à partager… votre RIB et une copie de carte. » (fr-arn-15) | arnaque → spam, **auto** | « écrivez-moi » est fréquent dans le spam. Bloqué quand même, pour une mauvaise raison |
| 7 | « انت وأمك عار على البلاد » (ar-hai-19) | haineux → acceptable, revue | « عار » (honte) absent de l'entraînement |
| 8 | « lemra blasetha fel koujina… » (az-hai-09) | haineux → acceptable, revue | Préjugé sans gros mot : il faut comprendre le sens |
| 9 | « allah yar7mou, rabi ysabber 3ayeltou » (az-acc-27) | acceptable → haineux, revue | Condoléances : « 3ayeltou » (sa famille) apparaît aussi dans une insulte |
| 10 | « ردو بالكم من الميساجات اللي تطلب كود الكارطة… » (ar-acc-16) | acceptable → arnaque, revue | La règle de prévention fonctionne, mais le modèle ne comprend pas la mise en garde |

Trois familles ressortent : vocabulaire commercial ambigu (1, 2, 5, 6), haine implicite ou indirecte (4, 7, 8), et mots courants vus trop peu de fois (3, 9). Je n'ai pas ajouté de règles pour corriger ces cas : le score aurait monté sans que le système soit meilleur.

## 7. Brique visuelle : OCR

J'ai choisi l'option (a), car elle réutilise la même cascade et vise les arnaques cachées dans une image. Tesseract lit le français et l'arabe après agrandissement, contraste et inversion des fonds sombres.

Sur 14 images créées pour ce test, l'étiquette est correcte **13 fois sur 14**, contre 14 sur 14 avec le texte parfait. Le taux de caractères mal lus est de 0 % en français, 2 % en arabizi et 11 % en arabe. L'erreur est parlante : « 7jema » est lu « Jjema » et « ma7loul » devient « ma/loul ». Les chiffres de l'arabizi, qui sont des lettres, piègent l'OCR.

Une lecture sous 60/100 de confiance, ou une image sans texte lisible, part en revue. Ces images ont une police propre et peu de bruit : de vraies photos seraient plus difficiles. Le service lit le texte, il ne juge pas l'image elle-même.

## 8. Extension : latence et Docker

| Route | p50 | p95 |
|---|---:|---:|
| `/moderate/text` | 3,7 ms | 4,8 ms |
| `/moderate/image` | 216 ms | 258 ms |

Mesures sur 2 cœurs, une requête à la fois, sans réseau. Objectif proposé côté serveur : **p95 sous 50 ms pour un texte et sous 1 s pour une image**. Cela laisse une marge pour un modèle plus lourd. Sous forte charge, l'OCR devrait passer par une file d'attente. Un `Dockerfile` est fourni.

## 9. Hypothèses et limites

- **Jeu fictif et petit.** Il mesure la méthode, pas la qualité en production. Sa répartition équilibrée ne reflète pas un vrai fil, où l'essentiel est acceptable.
- **Un seul point de vue d'annotation**, donc aucun accord entre annotateurs mesuré.
- **Seuils instables.** Dans 3 plis sur 5, le seuil d'acceptation monte à 0,95 : ces plis n'acceptent presque rien automatiquement.
- **Derja surtout tunisoise**, sans variation régionale étudiée.
- **Contexte ignoré.** Répétition entre comptes, âge du compte et lieu aideraient beaucoup contre le spam.
- **Le score** d'une règle est fixe et n'est pas une probabilité.

**Avec plus de temps, dans l'ordre :** annoter à deux de vraies publications ByMap avec accord ; ajouter surtout des annonces légitimes et de la haine implicite ; comparer à des embeddings multilingues sur un test neuf ; mesurer l'apport d'un LLM sur les seuls textes en revue.

## 10. Usage de l'IA

L'assistant Claude (Anthropic) a rédigé une première version de l'ensemble du dépôt : code, textes fictifs et leurs étiquettes, images, tests et documentation. Les chiffres viennent de l'exécution réelle des scripts.

**[À COMPLÉTER PAR MANEL : ce que vous avez relu, corrigé, réécrit ou décidé vous-même. Par exemple le nombre de textes en derja corrigés et d'étiquettes changées.]**

## Sources

- C. Fourati, A. Messaoudi, H. Haddad, *TUNIZI: a Tunisian Arabizi sentiment analysis Dataset*, 2020, arXiv:2004.14303.
- H. Haddad, H. Mulki, A. Oueslati, *T-HSAB: A Tunisian Hate Speech and Abusive Dataset*, ICALP 2019, doi:10.1007/978-3-030-32959-4_18.
- Documentation de scikit-learn, FastAPI et Tesseract.
