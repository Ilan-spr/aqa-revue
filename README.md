# Apprendre de juges imparfaits

**Comment les modèles d'évaluation de la qualité d'action gèrent la subjectivité de la notation sportive.** Revue de littérature (8 pages, format IEEE conference), cours MA_NTDA « New Technologies in Data Analysis – Applied ML », HES-SO Master, décembre 2026. Ilan Springenfeld et Aurélien Boyer.

## Ce que le paper affirme

Dans les sports à juges (plongeon, gymnastique, patinage…), la note est une opinion bruitée et parfois biaisée. Un modèle d'AQA (*action quality assessment*) n'apprend donc pas la qualité d'un geste : il apprend à imiter un panel. Le paper classe les modèles en quatre stratégies, selon l'endroit où ils traitent cette subjectivité :

1. **assouplir l'étiquette** (USDL, MUSDL, DAE) ;
2. **comparer à une vidéo de référence** (CoRe, T²CR) ;
3. **suivre le règlement** (FineParser, FineGrade ; paliers : GDLT, CoFInAl) ;
4. **expliquer la note** (NAE-AQA, NS-AQA, IRIS).

Questions de recherche : d'où vient la subjectivité (Section III) ; comment fonctionnent les familles de modèles (IV, V) ; que montrent les résultats (VI).

## Sur quoi il s'appuie

39 sources, toutes listées avec leur lien et les sections où elles servent dans [`sources/SOURCES.md`](sources/SOURCES.md). La recherche (Consensus, liste Awesome-AQA, revue de Yin et al., suivi des citations), les critères de sélection et les règles de lecture des chiffres sont décrits dans [`methode/METHODE.md`](methode/METHODE.md). Règle principale : les chiffres « annoncés » par un article et ceux du benchmark de Zhou et al. (2026) ne sont jamais comparés pour classer des méthodes.

## Ce que nous avons calculé

Un seul calcul original, sur les annotations publiques de MTL-AQA (7 notes de juges par plongeon), découpage de test des modèles (353 plongeons) :

- un juge seul, ramené à l'échelle de la note finale, s'accorde avec le panel recalculé sans lui à un SRCC de **0,972** (IC 95 % par compétition : 0,955–0,979) ;
- les meilleurs modèles atteignent 0,9512 (CoRe, chiffre annoncé) et 0,9529 (T²CR, benchmark de Zhou et al.) ;
- ce n'est pas un plafond : la note d'un panel de 7 juges a une fiabilité d'environ 0,99.

Ce que ce calcul montre, comment il est construit, ses contrôles et ses limites : [`resultats/RESULTATS.md`](resultats/RESULTATS.md).

## Contenu

| Dossier | Contenu |
| :--- | :--- |
| [`paper/`](paper/) | `main.pdf` (version rendue), `main.tex`, `references.bib`, `titres_cliquables.py` (met le lien de chaque source dans son titre ; déjà appliqué au `.bib`) |
| [`sources/`](sources/) | `SOURCES.md`, généré par `generer_sources.py` à partir du `.tex` et du `.bib` |
| [`methode/`](methode/) | `METHODE.md` : recherche, critères, règles de lecture, vérifications, usage de l'IA |
| [`analyse/`](analyse/) | `accord_juges.py` : le calcul original |
| [`resultats/`](resultats/) | `accord_juges.txt` (sortie brute) et `RESULTATS.md` |
| [`data/`](data/) | Vide : comment récupérer les annotations de MTL-AQA |
| [`presentation/`](presentation/) | Slides de la présentation (Quarto) ; `figures.py` produit les graphiques à partir de `resultats/accord_juges.txt` et du Tab. 8 de Zhou et al. (`donnees/zhou_tab8.csv`, contrôlé contre le Tableau III du paper) |

## Reproduire le calcul

Testé avec Python 3.14.4 sous Linux. Depuis la racine du dépôt :

```bash
python3 -m venv .venv && source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

```bash
git clone --depth 1 https://github.com/nzl-thu/MUSDL.git /tmp/musdl
```

```bash
cp /tmp/musdl/MTL-AQA/data/info/*.pkl data/
```

```bash
python analyse/accord_juges.py data/ | diff - resultats/accord_juges.txt && echo identique
```

Environ 30 s. La graine est fixe (2026) : la sortie doit être identique à `resultats/accord_juges.txt`. Les empreintes des fichiers de données sont dans [`data/README.md`](data/README.md).

Régénérer les graphiques puis les slides (Quarto 1.6 ou plus récent) :

```bash
python presentation/figures.py
```

```bash
quarto render presentation/slides.qmd
```

Régénérer la liste des sources :

```bash
python sources/generer_sources.py
```

## Compiler le paper

pdfLaTeX, puis BibTeX, puis deux fois pdfLaTeX, depuis `paper/` (ou sur Overleaf).

## Usage de l'IA

Consensus a fourni une première base de sources ; le tri s'est fait ensuite dans la liste Awesome-AQA. Les assistants Claude (Anthropic) et Gemini (Google) ont servi à structurer le plan, proposer et reformuler le texte, trier les relectures et vérifier les chiffres. Claude a écrit les scripts ; nous en avons ensuite vérifié le fonctionnement. La mise en forme de ce dépôt (réorganisation, réécriture du script et de sa documentation sans changement des calculs) a été faite avec Claude Code. Chaque proposition a été critiquée et validée par nous ; nous restons responsables de l'exactitude du texte et des sources. Détails : [`methode/METHODE.md`](methode/METHODE.md#7-usage-de-lia-générative).

Les données de MTL-AQA et les articles cités restent la propriété de leurs auteurs.
