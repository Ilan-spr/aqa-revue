# Méthode

Comment le paper a été construit : question, recherche des sources, critères, règles de lecture des chiffres, calcul original, usage de l'IA et relecture par les pairs. La Section II du paper en est le résumé.

## 1. Question de recherche

Comment les modèles d'apprentissage profond d'évaluation de la qualité d'une action (AQA) composent-ils avec la subjectivité des notes dans les sports à juges ?

- **QR1.** D'où vient la subjectivité des notes, et en quoi diffère-t-elle selon les sports et leurs systèmes de notation ? (Section III)
- **QR2.** Quelles familles de modèles y répondent, et comment fonctionne chacune ? (Sections IV et V)
- **QR3.** Que montrent les résultats, et pourquoi aucun modèle n'est-il le meilleur partout ? (Section VI)

## 2. Recherche des sources

1. **Consensus** (moteur de recherche d'articles scientifiques), requête :
   > How do deep learning models (such as Spatio-Temporal Transformers and GCNs) perform in Action Quality Assessment (AQA) for subjective sports scoring, and how do they integrate rule consistency and judge uncertainty?

   Environ une centaine d'articles. Cette recherche nous a surtout menés à la liste Awesome-AQA.
2. **[Awesome-AQA](https://github.com/ZhouKanglei/Awesome-AQA)**, la liste qui accompagne la revue de Zhou et al. (Pattern Recognition, 2026) : notre source principale. Le tri s'est fait en la parcourant à la lumière de nos questions de recherche et des familles de modèles que nous avions définies.
3. **La revue de Yin et al. (2025)** et le **suivi des citations**, en amont et en aval, ont complété le corpus.

## 3. Critères

- **Retenus :** travaux d'AQA sur vidéo de sports à juges qui traitent la subjectivité des notes, leur incertitude ou les règles de notation ; briques nécessaires pour les comprendre (réseaux de base, jeux de données, études sur les juges). Priorité aux articles récents et aux travaux importants du domaine, en particulier ceux qui portent sur les juges.
- **Écartés :** geste chirurgical, rééducation, fitness, où la note ne vient pas d'un panel qui applique un règlement.
- **Clôture :** novembre 2026. Les sources conseillées par nos relecteurs ont été ajoutées après la relecture.
- **Corpus :** 39 sources citées, listées avec leur lien et leur rôle dans [`../sources/SOURCES.md`](../sources/SOURCES.md).

## 4. Règles de lecture des chiffres

- Les chiffres **« annoncés »** viennent de l'article d'origine (Section V du paper : chaque méthode face à ce qu'elle remplace, dans son propre article).
- Les chiffres du **« benchmark »** viennent de la réimplémentation commune de Zhou et al. (Section VI : comparaison entre méthodes).
- Nous ne mettons jamais les deux côte à côte pour classer des méthodes, seulement pour mesurer l'écart entre résultats annoncés et reproduits.
- Aucun des articles ne teste la significativité de ses gains ; nous le signalons, et nous comparons les écarts à la variation d'un entraînement à l'autre publiée par Zhou et al.
- Nos propres interprétations sont signalées comme telles dans le texte (« notre lecture », « notre calcul », « hypothèse »).

## 5. Vérifications faites sur les sources

- Chaque référence citée porte un lien (arXiv, CVF, IJCAI, page d'auteur ou d'éditeur), en accès libre sauf pour Emerson et al. (2009) : le lien mène à la notice RePEc, et le texte, sous abonnement, a été lu par l'accès de l'école.
- Les métadonnées (auteurs, titre, lieu, année, volume, pages) ont été contrôlées contre la page de l'éditeur ou d'arXiv ; il ne reste aucun doute ouvert (aucune source « à vérifier » dans `sources/SOURCES.md`). Deux informations sont omises faute de confirmation : les pages de FineGrade et le DOI de DAE, pour lequel trois valeurs différentes circulent.
- Les chiffres repris d'un article ont été relus dans l'article lui-même. Deux exemples où cette relecture a changé le texte : le gain d'USDL (0,8905 → 0,9066) est mesuré **sans** DD ; les SRCC de l'ablation de FineGrade sont mesurés contre la **note totale**, pas contre chaque sous-note.
- Le tableau du benchmark de Zhou et al. a été relu en entier. Pour RG et Fis-V, plusieurs moyennes publiées ne correspondent pas à la moyenne de Fisher de leurs propres sous-catégories (par exemple CoRe en RG : 0,7348, sous chacun de ses quatre agrès). Le paper reprend les chiffres publiés et signale l'écart dans la légende du Tableau III.

## 6. Calcul original

Sur les annotations publiques de MTL-AQA, nous avons mesuré l'accord entre juges et la part du DD dans la note, pour situer les modèles par rapport aux juges. Méthode, résultats et limites : [`../resultats/RESULTATS.md`](../resultats/RESULTATS.md).

## 7. Usage de l'IA générative

Déclaration demandée par le cours (outil et type de travail). Elle reprend celle de la Section II du paper :

| Outil | Usage |
| :--- | :--- |
| Consensus | Première base de sources ; le tri s'est fait ensuite dans la liste Awesome-AQA (§ 2) |
| Claude (Anthropic) et Gemini (Google) | Structurer le plan, proposer et reformuler le texte, trier les relectures, vérifier les chiffres |
| Claude (Anthropic) | Écriture des scripts (`analyse/`, `sources/generer_sources.py`, `paper/titres_cliquables.py`) ; nous en avons ensuite vérifié le fonctionnement |
| Claude Code (Anthropic) | Mise en forme de ce dépôt (décembre 2026) : réorganisation des fichiers, réécriture du script d'analyse et de sa documentation sans changement des calculs, vérification de la reproductibilité ; script des graphiques et premier jet des slides de la présentation, repris du paper |

Chaque proposition a été critiquée et validée par nous. Nous restons responsables de l'exactitude du texte, de l'existence des sources et de leur description.

## 8. Relecture par les pairs

Quatre relecteurs (A à D) ont relu la version du 28.11.2026. Les relectures et nos réponses ne sont pas publiées ici : les relectures appartiennent à leurs auteurs.
