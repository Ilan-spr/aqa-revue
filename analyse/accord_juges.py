"""Accord entre juges sur MTL-AQA : calcul original du paper (Sections VI-B et VII-B).

Question : à quel point un juge s'accorde-t-il avec le reste du panel, mesuré comme les
modèles d'AQA (SRCC contre la note du panel) ?

Données : annotations publiques de MTL-AQA (Parmar et Morris, CVPR 2019), version
redistribuée par le dépôt MUSDL (Tang et al., CVPR 2020), dossier MTL-AQA/data/info,
commit 205868a8. Voir data/README.md.
  - augmented_final_annotations_dict.pkl : 1 412 plongeons ; 7 notes de juges, DD, note finale
  - test_split_0.pkl : 353 plongeons, découpage de test des modèles (USDL, MUSDL, CoRe, ...)

Usage (depuis la racine du dépôt) : python analyse/accord_juges.py data/
Sortie attendue : resultats/accord_juges.txt (graine fixe, résultats identiques à chaque exécution).

Mesures, dans l'ordre de la sortie :
  [1] contrôle : note finale = DD x somme des 3 notes centrales
  [2] SRCC(DD seul, note finale) et SRCC(exécution seule, note finale)       -> paper, VI-B
  [3] SRCC entre deux juges (moyenne des 21 paires)                          -> non utilisée
  [4] SRCC d'un juge contre la moyenne des 6 autres, exécution seule         -> paper, VII-B
  [5] SRCC d'un juge seul ramené à l'échelle de la note finale (DD x 3 x sa note)
      contre la note recalculée sans lui                                     -> paper, VII-B
  [6] intervalles de confiance par compétition (bootstrap sur les vidéos)    -> paper, VII-B
  [7] fiabilité d'un panel de 7 juges (Spearman-Brown)                       -> paper, VII-B
  [8] contrôle : les 7 notes sont-elles déjà triées dans le fichier ?
Le calcul est fait sur tous les plongeons (contrôle de robustesse), puis sur le découpage de test.
Le générateur aléatoire est partagé entre les deux blocs, dans cet ordre : retirer le premier
bloc changerait les intervalles du second à la 4e décimale.
"""

import pickle
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

SEED = 2026
N_BOOT = 2000
N_PERM = 200  # permutations pour la référence du contrôle [8]


class SafeUnpickler(pickle.Unpickler):
    """N'accepte que les tableaux NumPy : un fichier pickle peut sinon exécuter du code."""

    ALLOWED = {
        ("numpy", "ndarray"),
        ("numpy", "dtype"),
        ("numpy.core.multiarray", "_reconstruct"),
        ("numpy._core.multiarray", "_reconstruct"),
    }

    def find_class(self, module, name):
        if (module, name) not in self.ALLOWED:
            raise pickle.UnpicklingError(f"classe refusée : {module}.{name}")
        if module in ("numpy.core.multiarray", "numpy._core.multiarray"):
            import importlib

            try:  # NumPy 2 a renommé numpy.core en numpy._core
                return getattr(importlib.import_module("numpy._core.multiarray"), name)
            except ImportError:
                return getattr(importlib.import_module("numpy.core.multiarray"), name)
        return getattr(np, name)


def load(path):
    with open(path, "rb") as f:
        return SafeUnpickler(f, encoding="latin1").load()


def srcc(a, b):
    return spearmanr(a, b).statistic


def boot_ci(fn, n, rng):
    """Intervalle de confiance à 95 % par bootstrap sur les plongeons (percentiles 2,5 et 97,5)."""
    vals = [fn(rng.integers(0, n, n)) for _ in range(N_BOOT)]
    return np.percentile(vals, [2.5, 97.5])


def analyse(name, keys, ann, rng):
    J = np.array([ann[k]["judge_scores"] for k in keys], dtype=float)  # (n, 7) notes des juges
    dd = np.array([ann[k]["difficulty"] for k in keys], dtype=float)
    final = np.array([ann[k]["final_score"] for k in keys], dtype=float)
    n = len(keys)
    execution = np.sort(J, axis=1)[:, 2:5].sum(axis=1)  # somme des 3 notes centrales

    # [1] Règle de calcul : note finale = DD x somme des 3 notes centrales (tolérance 0,06).
    regle_ok = np.mean(np.abs(dd * execution - final) < 0.06)

    # [2] Part du classement portée par chaque composante de la note.
    dd_final = srcc(dd, final)
    exec_final = srcc(execution, final)
    ci_dd = boot_ci(lambda i: srcc(dd[i], final[i]), n, rng)
    ci_exec = boot_ci(lambda i: srcc(execution[i], final[i]), n, rng)

    # [3] Accord entre deux juges, sur la note d'exécution (0 à 10).
    paires = [srcc(J[:, a], J[:, b]) for a, b in combinations(range(7), 2)]

    # [4] Un juge contre la moyenne des six autres, sur la note d'exécution (0 à 10).
    loo = [srcc(J[:, j], np.delete(J, j, axis=1).mean(axis=1)) for j in range(7)]

    # [5] Un juge seul, ramené à l'échelle de la note finale (DD x 3 x sa note), contre la note
    #     recalculée sans lui : DD x 3 x moyenne des 4 notes centrales des 6 autres juges
    #     (sur 6 notes, on retire la plus haute et la plus basse, comme le règlement sur 7).
    def juge_seul(idx, j):
        proxy = dd[idx] * 3 * J[idx, j]
        autres = np.sort(np.delete(J[idx], j, axis=1), axis=1)[:, 1:5].mean(axis=1) * 3
        return srcc(proxy, dd[idx] * autres)

    def juge_seul_moyen(idx):
        return np.mean([juge_seul(idx, j) for j in range(7)])

    sj = [juge_seul(np.arange(n), j) for j in range(7)]
    ci_sj = boot_ci(juge_seul_moyen, n, rng)

    # [6] Bootstrap par vidéo de compétition (clé[0]) : les plongeons d'une même compétition
    #     partagent leur panel et ne sont pas indépendants.
    video = np.array([k[0] for k in keys])
    vids = np.unique(video)
    idx_by_vid = {v: np.where(video == v)[0] for v in vids}

    def cluster_ci(fn):
        vals = []
        for _ in range(N_BOOT):
            pick = rng.choice(vids, len(vids), replace=True)
            vals.append(fn(np.concatenate([idx_by_vid[v] for v in pick])))
        return np.percentile(vals, [2.5, 97.5])

    ci_sj_c = cluster_ci(juge_seul_moyen)
    ci_dd_c = cluster_ci(lambda i: srcc(dd[i], final[i]))
    ci_exec_c = cluster_ci(lambda i: srcc(execution[i], final[i]))

    # [7] Fiabilité d'un panel de 7 juges. Corrélation (Pearson) entre DD x moyenne de 3 juges et
    #     DD x moyenne de 3 autres, sur toutes les paires de moitiés disjointes, puis extrapolation
    #     à 7 juges par Spearman-Brown : k r / (1 + (k - 1) r), k = 7/3.
    #     Hypothèses : juges interchangeables, erreurs indépendantes. Ordre de grandeur.
    def fiabilite(mult):
        r = []
        for a in combinations(range(7), 3):
            reste = [j for j in range(7) if j not in a]
            for b in combinations(reste, 3):
                r.append(np.corrcoef(mult * J[:, list(a)].mean(axis=1), mult * J[:, list(b)].mean(axis=1))[0, 1])
        r = float(np.mean(r))
        k = 7 / 3
        return r, k * r / (1 + (k - 1) * r)

    r_dd, fiab_dd = fiabilite(dd)
    r_sans, fiab_sans = fiabilite(np.ones(n))

    # [8] Les notes sont-elles déjà triées dans le fichier ? Si oui (près de 100 %), « juge j »
    #     serait la j-ième note et non un juge, et les mesures [4] et [5] seraient fausses.
    #     Référence : même proportion après permutation aléatoire des notes dans chaque ligne
    #     (générateur séparé, pour ne pas modifier les tirages des intervalles).
    def part_triee(M):
        return np.mean(np.all(np.diff(M, axis=1) >= 0, axis=1))

    triees = part_triee(J)
    rng_perm = np.random.default_rng(SEED)
    ref = [part_triee(rng_perm.permuted(J, axis=1)) for _ in range(N_PERM)]

    def ic(x):
        return f"[{x[0]:.4f} ; {x[1]:.4f}]"

    print(f"\n=== {name} : n = {n} plongeons, {len(vids)} compétitions ===")
    print(f"[1] Contrôle : note finale = DD x 3 notes centrales pour {regle_ok:.1%} des plongeons")
    print(f"[2] SRCC(DD seul, note finale)            = {dd_final:.4f}  IC95 plongeons {ic(ci_dd)}  compétitions {ic(ci_dd_c)}")
    print(f"    SRCC(exécution seule, note finale)    = {exec_final:.4f}  IC95 plongeons {ic(ci_exec)}  compétitions {ic(ci_exec_c)}")
    print(f"[3] SRCC entre deux juges, moyenne des 21 paires = {np.mean(paires):.4f}  (min {np.min(paires):.4f}, max {np.max(paires):.4f})  [non utilisée dans le paper]")
    print(f"[4] SRCC juge contre moyenne des 6 autres  = {np.mean(loo):.4f}  (min {np.min(loo):.4f}, max {np.max(loo):.4f})")
    print(f"[5] SRCC juge seul x DD contre panel sans lui = {np.mean(sj):.4f}  (min {np.min(sj):.4f}, max {np.max(sj):.4f})")
    print(f"[6] IC95 de [5] : plongeons {ic(ci_sj)}  compétitions {ic(ci_sj_c)}")
    print(f"[7] Fiabilité d'un panel de 7 : {fiab_dd:.4f} avec DD (r moitiés = {r_dd:.4f}) ; {fiab_sans:.4f} sans DD (r moitiés = {r_sans:.4f})")
    print(f"[8] Contrôle : lignes déjà triées {triees:.1%} ; attendu si l'ordre était aléatoire {np.mean(ref):.1%} "
          f"(percentiles 2,5-97,5 : {np.percentile(ref, 2.5):.1%} - {np.percentile(ref, 97.5):.1%})")


def main():
    root = Path(sys.argv[1])
    ann = load(root / "augmented_final_annotations_dict.pkl")
    test = [tuple(k) for k in load(root / "test_split_0.pkl")]
    manquants = [k for k in test if k not in ann]
    if manquants:
        sys.exit(f"{len(manquants)} plongeons du découpage de test absents des annotations")
    rng = np.random.default_rng(SEED)
    analyse("Tous les plongeons, contrôle de robustesse (non utilisé dans le paper)", sorted(ann), ann, rng)
    analyse("Découpage de test des modèles (utilisé dans le paper)", test, ann, rng)


if __name__ == "__main__":
    main()
