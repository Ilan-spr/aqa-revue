"""Rend les titres cliquables dans un fichier BibTeX et retire l'adresse imprimée.

Pour chaque entrée dont le champ note contient \\url{...}, l'adresse est déplacée dans le titre :
title = {{\\href{URL}{Titre}}}. Le reste du champ note est conservé.
main.tex doit charger \\usepackage[hidelinks]{hyperref}.

Usage : python titres_cliquables.py references.bib references_cliquables.bib
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
out, n = [], 0
for part in re.split(r"(?=\n@)", text):
    note = re.search(r"\n(\s*)note(\s*)=\s*\{(.*)\},?\n", part)
    title = re.search(r"\n(\s*)title(\s*)=\s*\{(.*)\},?\n", part)
    if note and title and "\\url{" in note.group(3) and "\\href{" not in title.group(3):
        url = re.search(r"\\url\{([^}]*)\}", note.group(3)).group(1)
        rest = re.sub(r",?\s*\\url\{[^}]*\}", "", note.group(3)).strip().rstrip(",")
        part = part.replace(title.group(0), "\n%stitle%s= {{\\href{%s}{%s}}},\n" % (title.group(1), title.group(2), url, title.group(3)), 1)
        part = part.replace(note.group(0), ("\n%snote%s= {%s},\n" % (note.group(1), note.group(2), rest)) if rest else "\n", 1)
        part = part.replace("\n\n}", "\n}")
        n += 1
    out.append(part)
open(dst, "w", encoding="utf-8").write("".join(out))
print(f"{n} entrées converties -> {dst}")
