"""Graphiques de la présentation (presentation/figures/*.png).

Aucun chiffre n'est recopié à la main :
  - le calcul sur MTL-AQA est lu dans resultats/accord_juges.txt (sortie de analyse/accord_juges.py) ;
  - le benchmark vient de presentation/donnees/zhou_tab8.csv (Zhou et al., 2026, Tab. 8),
    contrôlé contre le Tableau III de paper/main.tex ;
  - les chiffres repris d'autres articles (CoRe 0,9512 ; FineGrade 0,701 et 0,469) sont
    vérifiés dans paper/main.tex ;
  - les deux exemples pédagogiques (SRCC et biais, étiquette souple) sont calculés ici et
    portent la mention « Exemple fictif » ; chacun est découpé en plusieurs images que la
    slide affiche l'une après l'autre ;
  - le plongeur animé et le masque de FineParser (SVG) sont des schémas, sans donnée.

Usage (depuis la racine du dépôt) : python presentation/figures.py
Dépendances : numpy, scipy, matplotlib.
"""

import csv
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "presentation" / "figures"
TEX = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
SORTIE = (ROOT / "resultats" / "accord_juges.txt").read_text(encoding="utf-8")

# Palette violette de la présentation (mêmes teintes que presentation/violet.scss).
# Deux séries au plus par graphique : violet foncé et violet clair, toujours étiquetées
# directement (contraste du violet clair < 3:1 sur blanc).
VIOLET, VIOLET_CLAIR, VIOLET_PALE = "#6a3ec8", "#bda3f6", "#ece4fe"
TEXTE, TEXTE2, GRILLE = "#26154a", "#6b6478", "#ebe7f2"

plt.rcParams.update({
    "font.size": 15,
    "axes.edgecolor": TEXTE2,
    "axes.labelcolor": TEXTE,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.titlecolor": TEXTE,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRILLE,
    "grid.linewidth": 0.8,
    "xtick.color": TEXTE2,
    "ytick.color": TEXTE2,
    "legend.frameon": False,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "figure.facecolor": "white",
    "svg.hashsalt": "aqa",
})
METADATA = {"Software": None}  # PNG identiques d'une exécution à l'autre


def virgule(x, nd):
    return f"{x:.{nd}f}".replace(".", ",")


def dans_le_paper(texte):
    if texte not in TEX:
        raise SystemExit(f"« {texte} » introuvable dans paper/main.tex")


def fictif(fig):
    fig.text(0.99, -0.03, "Exemple fictif", ha="right", va="top", fontsize=11, style="italic", color=TEXTE2)


def virgules(ax, x=True, y=True):
    fmt = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
    if x:
        ax.xaxis.set_major_formatter(fmt)
    if y:
        ax.yaxis.set_major_formatter(fmt)


def sauver(fig, nom):
    fig.savefig(OUT / f"{nom}.png", metadata=METADATA)
    plt.close(fig)
    print(f"figures/{nom}.png")


# --------------------------------------------------------------- lecture de la sortie
def bloc_test():
    i = SORTIE.index("=== Découpage de test")
    return SORTIE[i:]


def lire(motif):
    m = re.search(motif, bloc_test())
    if not m:
        raise SystemExit(f"motif introuvable dans accord_juges.txt : {motif}")
    return [float(g) for g in m.groups()]


# ------------------------------------------------------- 1. SRCC et biais (fictif)
# Quatre images superposées dans la slide (fragments) : le biais passe de 0 à −30 points.
def srcc_et_biais():
    juges = np.array([95, 88, 83, 80, 72, 65, 58, 50], dtype=float)
    modele = np.array([94, 87, 79, 81, 71, 66, 57, 51], dtype=float)  # 83 et 80 intervertis
    etendue = juges.max() - juges.min()
    rmse = lambda b: 100 * np.mean(((juges - (modele + b)) / etendue) ** 2)
    rmse_max = rmse(-30)
    for k, b in enumerate([0, -10, -20, -30]):
        pred = modele + b
        rho = spearmanr(juges, pred).statistic
        fig = plt.figure(figsize=(11, 4.6))
        gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], wspace=0.3, hspace=1.1)
        a = fig.add_subplot(gs[:, 0])
        a.plot([15, 100], [15, 100], color=TEXTE2, lw=1.2, ls="--")
        a.text(17, 95, "prédiction parfaite", color=TEXTE2, fontsize=11)
        if b:
            a.scatter(juges, modele, s=60, color=VIOLET_CLAIR, edgecolor="white", linewidth=1.5, zorder=2)
            a.text(91, 95, "biais 0", color=TEXTE2, fontsize=11, ha="right", va="center")
        a.scatter(juges, pred, s=80, color=VIOLET, edgecolor="white", linewidth=2, zorder=3)
        a.set(xlim=(15, 105), ylim=(15, 100), xlabel="Note des juges", ylabel="Note prédite",
              title=f"Biais du modèle : {b:+d} points".replace("+0", "0").replace("-", "−"))

        for ligne, (nom, v, vmax, texte) in enumerate([
            ("SRCC", rho, 1, virgule(rho, 3)),
            ("rMSE × 100", rmse(b), rmse_max, virgule(rmse(b), 1)),
        ]):
            ax = fig.add_subplot(gs[ligne, 1])
            ax.barh([0], [vmax], color=VIOLET_PALE, height=0.6)
            ax.barh([0], [v], color=VIOLET, height=0.6)
            ax.set(xlim=(0, vmax), yticks=[], xticks=[])
            ax.grid(False)
            for cote in ("left", "bottom"):
                ax.spines[cote].set_visible(False)
            ax.set_title(nom, loc="left", fontsize=13, pad=10)
            ax.set_title(texte, loc="right", fontsize=22, fontweight="bold", pad=6)
        fictif(fig)
        sauver(fig, f"srcc-biais-{k}")


# ------------------------------------------------ 2. Étiquette souple (fictif)
# Trois images superposées : la note du panel, l'étiquette souple, puis la prédiction et la perte.
def etiquette_souple():
    dans_le_paper("100,70")
    grille = np.arange(88, 113.01, 0.1)
    mu_t, s_t, mu_p, s_p = 100.7, 2.0, 99.5, 3.0

    def cloche(mu, s):
        p = np.exp(-((grille - mu) ** 2) / (2 * s**2))
        return p / p.sum()

    cible, pred = cloche(mu_t, s_t), cloche(mu_p, s_p)
    kl = float(np.sum(cible * np.log(np.maximum(cible, 1e-300) / pred)))
    haut = cible.max() * 1.5
    titres = ["Le panel donne un nombre", "On vise une cloche autour de ce nombre",
              "Le réseau prédit une cloche ; la perte compare les deux"]
    for k, titre in enumerate(titres):
        fig, a = plt.subplots(figsize=(10, 4.4))
        if k == 0:
            a.vlines(mu_t, 0, haut * 0.8, color=VIOLET, lw=4)
            a.text(mu_t + 0.4, haut * 0.8, "100,70", color=TEXTE, fontsize=15, fontweight="bold", va="top")
        else:
            a.vlines(mu_t, 0, haut * 0.8, color=VIOLET_CLAIR, lw=2, ls="--")
            a.fill_between(grille, cible, color=VIOLET, alpha=0.25, lw=0)
            a.plot(grille, cible, color=VIOLET, lw=2.5)
            a.text(mu_t + 2.3, cible.max() * 0.9, f"étiquette souple\n(σ = {virgule(s_t, 0)} points)", color=TEXTE, fontsize=12)
        if k == 2:
            a.plot(grille, pred, color=VIOLET_CLAIR, lw=2.5)
            a.text(mu_p - 8.5, pred.max() * 0.95, "prédiction\ndu réseau", color=TEXTE, fontsize=12)
            a.text(112.5, haut * 0.95, f"perte = divergence KL = {virgule(kl, 2)}", ha="right", va="top",
                   fontsize=13, color=TEXTE)
        a.set(xlim=(88, 113), ylim=(0, haut), xlabel="Note finale", yticks=[], title=titre)
        a.spines["left"].set_visible(False)
        a.grid(axis="y", visible=False)
        virgules(a, y=False)
        fictif(fig)
        sauver(fig, f"etiquette-souple-{k}")


# ------------------------------------------------------- 3. Benchmark de Zhou
def benchmark():
    with open(ROOT / "presentation" / "donnees" / "zhou_tab8.csv", encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    jeux = ["MTL-AQA", "AQA-7", "FineDiving", "RG", "Fis-V", "LOGO"]
    methodes = list(dict.fromkeys(l["methode"] for l in lignes))
    val = {(l["methode"], l["jeu"]): (float(l["srcc"]), float(l["ecart_type"])) for l in lignes}
    nom = lambda m: "T²CR" if m == "T2CR" else m
    SPORT = {"MTL-AQA": "plongeon", "AQA-7": "sept sports", "FineDiving": "plongeon",
             "RG": "gymnastique rythmique", "Fis-V": "patinage", "LOGO": "natation artistique"}

    # Contrôle : arrondi à 3 décimales = Tableau III du paper (bloc SRCC).
    srcc_tex = TEX[TEX.index("label{tab:bench}"):TEX.index("Erreur relative rMSE")]
    for m in methodes:
        nom_tex = "T$^2$CR" if m == "T2CR" else m
        ligne = re.search(r"^" + re.escape(nom_tex) + r" &[^\n]*\\\\", srcc_tex, re.M)
        cellules = re.findall(r"0,\d{3}", ligne.group(0))
        attendu = [virgule(round(val[(m, j)][0], 3), 3) for j in jeux]
        if cellules != attendu:
            raise SystemExit(f"{m} : CSV {attendu} différent du Tableau III {cellules}")

    fig, axes = plt.subplots(2, 3, figsize=(12, 7), sharey=True, gridspec_kw={"hspace": 0.75, "wspace": 0.08})
    y = np.arange(len(methodes))[::-1]
    for ax, jeu in zip(axes.flat, jeux):
        meilleur = max(methodes, key=lambda m: val[(m, jeu)][0])
        for yi, m in zip(y, methodes):
            s, e = val[(m, jeu)]
            c = VIOLET if m == meilleur else VIOLET_CLAIR
            ax.errorbar(s, yi, xerr=e, fmt="o", ms=8 if m == meilleur else 7, color=c, mec="white", mew=1.5,
                        elinewidth=2, capsize=0, zorder=3 if m == meilleur else 2)
        lo = min(val[(m, jeu)][0] - val[(m, jeu)][1] for m in methodes)
        hi = max(val[(m, jeu)][0] + val[(m, jeu)][1] for m in methodes)
        marge = (hi - lo) * 0.08
        ax.set_xlim(lo - marge, min(1, hi + marge))
        ax.set_title(jeu, fontsize=14, pad=36)
        ax.text(0.5, 1.115, SPORT[jeu], transform=ax.transAxes, ha="center", fontsize=11, color=TEXTE2)
        ax.text(0.5, 1.025, f"meilleur : {nom(meilleur)}", transform=ax.transAxes, ha="center", fontsize=11, color=VIOLET)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="x", labelsize=12)
        virgules(ax, y=False)
    axes[0, 0].set_yticks(y, [nom(m) for m in methodes])
    axes[1, 0].set_yticks(y, [nom(m) for m in methodes])
    for ligne, titre in ((0, "Gestes courts"), (1, "Programmes longs")):
        haut = axes[ligne, 0].get_position().y1
        fig.text(0.02, haut + 0.12, titre, ha="left", va="bottom", fontsize=14, fontweight="bold", color=VIOLET)
    fig.text(0.5, 1.03, "SRCC, moyenne de trois entraînements ± un écart-type (Zhou et al., 2026, Tab. 8)",
             ha="center", va="bottom", fontsize=13, color=TEXTE)
    sauver(fig, "benchmark")


# ----------------------------------------------- 4. Un juge seul face aux modèles
def juge_contre_modeles():
    seul, seul_min, seul_max = lire(r"\[5\] SRCC juge seul x DD contre panel sans lui = (0\.\d+)  \(min (0\.\d+), max (0\.\d+)\)")
    _, _, ic_bas, ic_haut = lire(r"\[6\] IC95 de \[5\] : plongeons \[(0\.\d+) ; (0\.\d+)\]  compétitions \[(0\.\d+) ; (0\.\d+)\]")
    (sans_dd,) = lire(r"\[4\] SRCC juge contre moyenne des 6 autres  = (0\.\d+)")
    (fiab,) = lire(r"\[7\] Fiabilité d'un panel de 7 : (0\.\d+) avec DD")
    core = 0.9512
    dans_le_paper("0,9512 annoncé")
    with open(ROOT / "presentation" / "donnees" / "zhou_tab8.csv", encoding="utf-8") as f:
        t2cr = next(float(l["srcc"]) for l in csv.DictReader(f) if l["methode"] == "T2CR" and l["jeu"] == "MTL-AQA")
    dans_le_paper(virgule(t2cr, 4) + " dans le benchmark")

    lignes = [
        ("Un juge seul × DD\n(notre calcul)", seul, (ic_bas, ic_haut), VIOLET),
        ("CoRe, avec DD\n(chiffre annoncé)", core, None, VIOLET_CLAIR),
        ("T²CR\n(benchmark, 3 entraînements)", t2cr, None, VIOLET_CLAIR),
    ]
    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    for i, (nom, v, ic, c) in enumerate(lignes):
        yi = len(lignes) - 1 - i
        if ic:
            ax.plot(ic, [yi, yi], color=VIOLET_CLAIR, lw=6, alpha=0.6, solid_capstyle="round")
            ax.text(ic[0], yi + 0.25, f"IC 95 % (bootstrap sur les compétitions) : {virgule(ic[0], 3)}–{virgule(ic[1], 3)}",
                    fontsize=10, color=TEXTE2)
        ax.scatter([v], [yi], s=90, color=c, edgecolor="white", linewidth=2, zorder=3)
        ax.text(v + 0.0008, yi - 0.12, virgule(v, 4 if v in (core, t2cr) else 3), fontsize=13, color=TEXTE, va="center")
        ax.text(0.9295, yi, nom, ha="right", va="center", fontsize=12, color=TEXTE)
    ax.set(xlim=(0.93, 0.99), ylim=(-0.6, len(lignes) - 0.4), yticks=[], xlabel="SRCC avec la note du panel (test de MTL-AQA, 353 plongeons)")
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    virgules(ax, y=False)
    ax.text(0.99, -0.55, f"Sans DD, un juge contre les six autres : {virgule(sans_dd, 3)}.  "
            f"Fiabilité d'un panel de 7 : {virgule(fiab, 2)} (autre mesure, hors de cet axe).",
            ha="right", va="bottom", fontsize=10, color=TEXTE2)
    sauver(fig, "juge-contre-modeles")
    return seul, seul_min, seul_max


# ------------------------------------- 5. Part de la difficulté (slide de réserve)
def part_difficulte():
    d_seule, e_seule = 0.701, 0.469
    dans_le_paper("difficulté seule atteint 0,701")
    dans_le_paper("exécution seule 0,469")
    w = np.linspace(0.02, 0.98, 97)
    spearman = lambda r: 6 / np.pi * np.arcsin(r / 2)  # couple gaussien de corrélation r
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(w, spearman(np.sqrt(w)), color=VIOLET, lw=2, label="branche de difficulté parfaite")
    ax.plot(w, spearman(np.sqrt(1 - w)), color=VIOLET_CLAIR, lw=2.5, label="branche d'exécution parfaite")
    for v, t in [(d_seule, "FineGrade, difficulté seule"), (e_seule, "FineGrade, exécution seule")]:
        ax.axhline(v, color=TEXTE2, lw=1, ls=":")
        ax.text(0.03, v + 0.015, f"{t} : {virgule(v, 3)}", fontsize=11, color=TEXTE2)
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Part de la difficulté dans la variance de T = D + E",
           ylabel="SRCC contre la note totale T", title="Le SRCC d'une branche dépend du poids de sa sous-note")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.38))
    virgules(ax, x=False)
    fig.text(0.99, -0.2, "Calcul exact sous hypothèses : D et E indépendants et gaussiens, branches parfaites",
             ha="right", va="top", fontsize=10, style="italic", color=TEXTE2)
    sauver(fig, "part-difficulte")


# ------------------------------------------- 6. Plongeur animé (schéma, SVG)
# Illustration de l'introduction et de la stratégie « comparer » : un schéma, pas une vraie
# vidéo. Entrée verticale avec peu d'éclaboussures, ou entrée inclinée avec beaucoup.
def plongeur(rotation_finale, eclaboussure):
    return f'''<svg viewBox="0 0 240 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Plongeon schématique">
<rect x="0" y="66" width="82" height="8" rx="3" fill="#6b6478"/>
<rect x="8" y="74" width="14" height="190" fill="#d9c9fc"/>
<rect x="0" y="262" width="240" height="38" fill="#ece4fe"/>
<path d="M0 262 Q15 257 30 262 T60 262 T90 262 T120 262 T150 262 T180 262 T210 262 T240 262" fill="none" stroke="#bda3f6" stroke-width="3"/>
<path d="M70 44 Q125 -20 160 258" fill="none" stroke="#bda3f6" stroke-width="1.5" stroke-dasharray="4 6"/>
<g>
<animateMotion dur="3s" repeatCount="indefinite" path="M70 44 Q125 -20 160 258" keyPoints="0;0;1;1" keyTimes="0;0.15;0.8;1" calcMode="linear"/>
<g>
<animateTransform attributeName="transform" type="rotate" values="0;0;{rotation_finale};{rotation_finale}" keyTimes="0;0.15;0.8;1" dur="3s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.8;0.81;1" dur="3s" repeatCount="indefinite"/>
<circle cx="0" cy="-17" r="6.5" fill="#6a3ec8"/>
<path d="M0 -9 L0 8 M0 8 L-3 21 M0 8 L3 21 M0 -7 L-6 -19 M0 -7 L6 -19" stroke="#6a3ec8" stroke-width="5" stroke-linecap="round" fill="none"/>
</g>
</g>
<g transform="translate(160 262) scale({eclaboussure})" fill="#9d7aec">
<ellipse cx="0" cy="0" rx="18" ry="5" opacity="0">
<animate attributeName="opacity" values="0;0;0.8;0" keyTimes="0;0.8;0.84;1" dur="3s" repeatCount="indefinite"/>
</ellipse>
''' + "".join(f'''<circle cx="{x}" cy="0" r="3.5" opacity="0">
<animate attributeName="cy" values="0;0;{h};-2" keyTimes="0;0.8;0.9;1" dur="3s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.8;0.82;1" dur="3s" repeatCount="indefinite"/>
</circle>
''' for x, h in [(-12, -18), (-5, -28), (4, -24), (12, -16)]) + "</g>\n</svg>"


def plongeurs():
    for nom, rotation, eclaboussure in [("plongeon-net", 900, 1.0), ("plongeon-eclabousse", 860, 2.2)]:
        (OUT / f"{nom}.svg").write_text(plongeur(rotation, eclaboussure) + "\n", encoding="utf-8")
        print(f"figures/{nom}.svg")


# ------------------------------------- 7. Masque de FineParser (schéma, SVG)
# Même image avant et après le masque : le masque garde le plongeur et les éclaboussures
# et efface le décor (tribunes, rampe, tremplin). Schéma, sans donnée.
def masque(avec_decor):
    decor = ""
    if avec_decor:
        tribunes = "".join(
            f'<rect x="{x}" y="{y}" width="14" height="9" rx="2" fill="#cfcad8"/>'
            for y in (14, 30, 46) for x in range(10, 250, 20))
        decor = (
            f'<rect x="0" y="0" width="260" height="62" fill="#efedf3"/>{tribunes}'
            '<path d="M14 196 L62 92" stroke="#8f889c" stroke-width="5"/>'
            '<path d="M24 196 L24 172 M38 196 L38 142 M52 196 L52 112" stroke="#8f889c" stroke-width="3"/>'
            '<rect x="56" y="84" width="70" height="7" rx="3" fill="#6b6478"/>'
            '<rect x="0" y="150" width="260" height="50" fill="#ece4fe"/>'
            '<path d="M0 150 Q15 146 30 150 T60 150 T90 150 T120 150 T150 150 T180 150 T210 150 T240 150 T270 150"'
            ' fill="none" stroke="#bda3f6" stroke-width="3"/>')
    fond = "#ffffff" if avec_decor else "#26154a"
    plongeur = ('<g transform="translate(170 138) rotate(180)">'
                '<circle cx="0" cy="-17" r="6.5" fill="#6a3ec8"/>'
                '<path d="M0 -9 L0 8 M0 8 L-2 22 M0 8 L2 22 M0 -7 L-3 -22 M0 -7 L3 -22" stroke="#6a3ec8"'
                ' stroke-width="5" stroke-linecap="round" fill="none"/></g>')
    gouttes = "".join(f'<circle cx="{170 + x}" cy="{150 + y}" r="3.5" fill="#9d7aec"/>'
                      for x, y in [(-14, -10), (-7, -20), (6, -17), (14, -8)])
    if not avec_decor:
        plongeur = plongeur.replace("#6a3ec8", "#ffffff")
        gouttes = gouttes.replace("#9d7aec", "#d9c9fc")
    return (f'<svg viewBox="0 0 260 200" xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-label="{"Image brute" if avec_decor else "Image masquée"}">'
            f'<rect width="260" height="200" rx="10" fill="{fond}"/>{decor}{plongeur}{gouttes}</svg>')


def masques():
    for nom, avec_decor in [("masque-avant", True), ("masque-apres", False)]:
        (OUT / f"{nom}.svg").write_text(masque(avec_decor) + "\n", encoding="utf-8")
        print(f"figures/{nom}.svg")


def main():
    OUT.mkdir(exist_ok=True)
    srcc_et_biais()
    etiquette_souple()
    benchmark()
    juge_contre_modeles()
    part_difficulte()
    plongeurs()
    masques()


if __name__ == "__main__":
    main()
