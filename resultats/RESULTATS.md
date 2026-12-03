# Résultats : accord entre juges sur MTL-AQA

Seul calcul original du paper (Sections VI-B et VII-B). Script : [`../analyse/accord_juges.py`](../analyse/accord_juges.py). Sortie brute : [`accord_juges.txt`](accord_juges.txt). Les numéros entre crochets renvoient aux lignes de la sortie.

## Question

Les modèles d'AQA publient un SRCC contre la note du panel, sans référence humaine. À quel point un juge s'accorde-t-il avec ses collègues, mesuré de la même façon, et les meilleurs modèles font-ils aussi bien ?

## Données et conditions

| | |
| :--- | :--- |
| Jeu de données | MTL-AQA (Parmar et Morris, CVPR 2019) : 1 412 plongeons ; pour chacun, 7 notes de juges, coefficient de difficulté (DD) et note finale |
| Version des annotations | Dépôt MUSDL (Tang et al., CVPR 2020), `MTL-AQA/data/info`, commit `205868a8` ; récupération : [`../data/README.md`](../data/README.md) |
| Découpage | `test_split_0.pkl` : 353 plongeons, 15 compétitions ; c'est le découpage sur lequel USDL, MUSDL, CoRe et les autres modèles sont évalués |
| Mesure | SRCC (corrélation de rang de Spearman), comme pour les modèles |
| Intervalles de confiance | Bootstrap, 2 000 tirages, percentiles 2,5 et 97,5 ; tirage des plongeons ou des compétitions |
| Graine | 2026 : la sortie est identique d'une exécution à l'autre |

## 1. Mesures utilisées dans le paper (découpage de test)

| Mesure | Valeur | Sortie | Section du paper |
| :--- | :---: | :---: | :--- |
| DD seul contre la note finale | 0,5595 | [2] | VI-B |
| Exécution seule (somme des 3 notes centrales) contre la note finale | 0,8715 | [2] | VI-B |
| Un juge contre la moyenne des six autres, note d'exécution (0 à 10) | 0,9555 | [4] | VII-B |
| **Un juge seul, ramené à l'échelle de la note finale, contre la note recalculée sans lui** | **0,9724** (0,9689 à 0,9761 selon le juge) | [5] | VII-B |
| IC 95 % de cette mesure, bootstrap sur les 15 compétitions | 0,9553–0,9792 | [6] | VII-B |
| Fiabilité d'un panel de 7 juges (Spearman-Brown), avec DD | 0,9943 | [7] | VII-B |

Phrases du paper qui utilisent ces valeurs :

- **VI-B** : « sur le découpage de test de MTL-AQA, le DD seul classe les plongeons à un SRCC de 0,56 face à la note finale, la somme des trois notes centrales d'exécution à 0,87 (notre calcul). »
- **VII-B** : « le SRCC moyen vaut 0,97 (de 0,969 à 0,976 selon le juge ; intervalle de confiance à 95 % par bootstrap sur les compétitions : 0,955–0,979). […] sur la seule note d'exécution, un juge s'accorde avec la moyenne des six autres à 0,956. […] la note d'un panel de sept juges est plus fiable qu'un juge isolé (fiabilité estimée à 0,99) ».

### Comment la mesure centrale [5] est construite

Pour chaque juge *j* et chaque plongeon :

- côté juge : DD × 3 × (note du juge *j*), c'est-à-dire la note finale qu'aurait donnée un panel de trois copies de ce juge ;
- côté panel : DD × 3 × (moyenne des 4 notes centrales des 6 autres juges). Sur 6 notes, on retire la plus haute et la plus basse, comme le règlement le fait sur 7.

Le SRCC entre ces deux séries est calculé pour chacun des 7 juges ; la valeur rapportée est leur moyenne.

### Comparaison avec les modèles (VII-B)

| Référence | SRCC sur le test de MTL-AQA | Origine du chiffre |
| :--- | :---: | :--- |
| Un juge seul (ce calcul) | 0,9724 (IC par compétition : 0,9553–0,9792) | sortie [5] et [6] |
| CoRe, avec DD | 0,9512 | annoncé par ses auteurs (Yu et al., ICCV 2021) |
| T²CR | 0,9529 | benchmark de Zhou et al. (2026), moyenne de 3 entraînements |

Lecture retenue dans le paper : les meilleurs modèles s'accordent un peu moins bien avec le panel qu'un juge seul. Ce n'est pas un plafond : un modèle prédit la note du panel, et un panel de 7 juges est plus fiable qu'un juge isolé (0,99).

## 2. Contrôles

| Contrôle | Résultat (test) | Sortie | Rôle |
| :--- | :--- | :---: | :--- |
| La note finale suit-elle la règle DD × somme des 3 notes centrales ? | Oui pour 97,7 % des plongeons (écart < 0,06) | [1] | Vérifie que les champs du fichier sont bien lus. Les plongeons qui s'en écartent sont gardés et n'ont pas été examinés un par un. |
| Les 7 notes sont-elles déjà triées dans le fichier ? | 6,8 % des lignes ; 7,6 % attendus si l'ordre des notes était aléatoire (5,9 % à 9,9 %) | [8] | Si les notes étaient triées, « juge *j* » désignerait la *j*-ième note et non une place de juge, et les mesures [4] et [5] seraient fausses. |
| Les plongeons d'une même compétition sont-ils indépendants ? | Non : ils partagent leur panel. L'IC par compétition (0,9553–0,9792) est plus large que l'IC par plongeon (0,9646–0,9770). | [6] | Le paper cite l'intervalle par compétition. |
| La fiabilité du panel tient-elle sans le DD ? | 0,9916 sans DD, contre 0,9943 avec | [7] | Le « 0,99 » du paper ne vient pas du DD commun aux deux moitiés. |
| Le résultat dépend-il du découpage ? | Sur les 1 412 plongeons : juge seul 0,9706 (IC par compétition 0,9538–0,9798) | bloc « Tous les plongeons » | Contrôle de robustesse ; ces chiffres ne sont pas utilisés dans le paper. |

## 3. Mesure calculée mais non utilisée dans le paper

| Mesure | Valeur (test) | Sortie | Pourquoi elle reste |
| :--- | :---: | :---: | :--- |
| SRCC entre deux juges, moyenne des 21 paires | 0,9267 (0,9078 à 0,9418) | [3] | Situe l'accord d'un juge avec un seul collègue, en dessous de son accord avec la moyenne des six autres (0,9555). |

Les intervalles de confiance de la mesure [2] (DD seul et exécution seule) sont aussi dans la sortie ; le paper ne les cite pas.

## 4. Limites

- **Les deux cibles ne sont pas les mêmes.** Le juge est comparé au panel recalculé sans lui, le modèle à la note officielle, qui inclut tous les juges.
- **La position d'un juge dans le vecteur n'est pas une identité** : « juge 3 » n'est pas la même personne d'une compétition à l'autre.
- **Le panel « sans lui » n'est pas indépendant du juge** : même compétition, même ordre de passage.
- **Le DD est multiplié des deux côtés**, ce qui gonfle l'accord (0,9555 sans DD, 0,9724 avec). C'est voulu, pour comparer aux modèles qui reçoivent le DD.
- **Seulement 15 compétitions** : l'intervalle de confiance par compétition est approximatif.
- **Le test et l'entraînement des modèles viennent des mêmes compétitions.** Le jeu entier et le découpage de test comptent tous deux 15 compétitions : le découpage se fait par plongeon. Les modèles ont donc vu ces panels de juges pendant leur entraînement, ce qui joue plutôt en leur faveur dans la comparaison.
- **Incertitude des modèles** : l'écart-type de CoRe d'un entraînement à l'autre est de 0,031 dans le benchmark de Zhou et al. La conclusion repose surtout sur T²CR, dont l'écart-type y est de 0,0012. L'intervalle de confiance ci-dessus ne couvre que l'incertitude côté juge.
- **Le benchmark de Zhou et al. ne précise pas si les modèles reçoivent le DD** sur MTL-AQA ; seul le chiffre de CoRe (0,9512) est garanti avec DD.
- **La fiabilité de Spearman-Brown** est calculée en Pearson, avec des juges supposés interchangeables et des erreurs indépendantes : c'est un ordre de grandeur.
- **Un seul sport et un seul jeu de données.**

## Reproduire

Commandes dans le [`README`](../README.md#reproduire-le-calcul). Testé le 3.12.2026 dans une copie vierge du dépôt avec Python 3.14.4, NumPy 2.5.5 et SciPy 1.18.1 (environ 30 s). Les valeurs sont identiques à celles d'une exécution du 1.12.2026 avec Python 3.13, NumPy 2.5 et SciPy 1.18. Les autres versions de NumPy n'ont pas été testées.
