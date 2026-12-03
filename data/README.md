# Données

Ce dossier reste vide dans le dépôt : les annotations de MTL-AQA appartiennent à leurs auteurs (Parmar et Morris, CVPR 2019) et ne sont pas redistribuées ici.

Le calcul utilise la version redistribuée par le dépôt MUSDL ([`MTL-AQA/data/info`](https://github.com/nzl-thu/MUSDL/tree/master/MTL-AQA/data/info), commit `205868a8`). Depuis la racine du dépôt :

```bash
git clone --depth 1 https://github.com/nzl-thu/MUSDL.git /tmp/musdl
```

```bash
cp /tmp/musdl/MTL-AQA/data/info/*.pkl data/
```

`--depth 1` récupère la dernière version de MUSDL, qui était `205868a8` au 3.12.2026. Les empreintes ci-dessous permettent de vérifier que les fichiers sont bien ceux du calcul :

```bash
sha256sum data/*.pkl
```

| Fichier | SHA-256 |
| :--- | :--- |
| `augmented_final_annotations_dict.pkl` | `1400c5a250af764e1ab93ca0f9ef2fcc09cbf23f01130754a9ff3309ff355735` |
| `test_split_0.pkl` | `c25d6619e0044182ab303b64f4c0386510c2e17d302aad28f08c5e461319904a` |
| `train_split_0.pkl` | `87d5dd2fe704af5ae1130b8d3ab66d2d4287346363fa37f52cee27dfb6730e52` |

`train_split_0.pkl` n'est pas lu par le script ; il est copié avec les autres.

Les fichiers `.pkl` sont ignorés par git (`.gitignore`). Le script ne charge que des tableaux NumPy (liste blanche) : un fichier `.pkl` qui contiendrait autre chose, par exemple du code, est refusé.
