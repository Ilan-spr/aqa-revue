"""Génère sources/SOURCES.md à partir de paper/references.bib et paper/main.tex.

Pour chaque source citée : numéro IEEE (ordre de première citation), auteurs, année, titre,
lieu de publication, lien, sections où elle est citée, état de vérification.
Une source est « à vérifier » si un commentaire % CHECK suit son entrée dans le .bib.

Usage (depuis la racine du dépôt) : python sources/generer_sources.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
bib = (ROOT / "paper" / "references.bib").read_text(encoding="utf-8")

# Ordre de première citation et sections
body = tex[tex.index("\\begin{document}"):]
order, sections, current = [], {}, "Résumé"
for m in re.finditer(r"\\section\{([^}]*)\}|\\cite\{([^}]*)\}", body):
    if m.group(1):
        current = m.group(1)
        continue
    for key in (k.strip() for k in m.group(2).split(",")):
        if key not in order:
            order.append(key)
        sections.setdefault(key, [])
        if current not in sections[key]:
            sections[key].append(current)

# Entrées du .bib (un commentaire placé après une entrée la concerne)
entries = {}
matches = list(re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", bib, re.S))
for i, m in enumerate(matches):
    fields = m.group(3) + "\n"
    end = matches[i + 1].start() if i + 1 < len(matches) else len(bib)
    after = bib[m.end():end]

    def field(name, fields=fields):
        f = re.search(r"\n\s*" + name + r"\s*=\s*(\{(.*)\}|[^,\n]+),?\s*(?=\n)", fields)
        if not f:
            return ""
        return (f.group(2) if f.group(2) is not None else f.group(1)).strip()

    link = re.search(r"\\href\{([^}]*)\}", fields) or re.search(r"\\url\{([^}]*)\}", fields)
    entries[m.group(2)] = {
        "author": field("author"),
        "title": field("title"),
        "year": field("year"),
        "venue": field("booktitle") or field("journal") or field("howpublished") or field("note"),
        "link": link.group(1) if link else (("https://doi.org/" + field("doi")) if field("doi") else ""),
        "check": "% CHECK" in after,
    }

ACCENTS = [("{\\'e}", "é"), ("\\'e", "é"), ("\\'E", "É"), ('{\\"o}', "ö"), ('\\"o', "ö"), ("\\^o", "ô"),
           ("\\`e", "è"), ("{\\c c}", "ç"), ('{\\"u}', "ü"), ('\\"u', "ü")]


def clean(text):
    text = re.sub(r"\\href\{[^}]*\}\{(.*)\}", r"\1", text)
    text = re.sub(r"\\url\{[^}]*\}", "", text)
    for a, b in ACCENTS:
        text = text.replace(a, b)
    text = text.replace("$^2$", "²").replace("--", "–")
    return re.sub(r"[{}$\\]", "", text).strip().strip(",").strip()


def authors(text):
    names = [n.strip() for n in clean(text).split(" and ")]
    family = lambda n: n.split(",")[0] if "," in n else n.split()[-1]
    if len(names) > 2:
        return family(names[0]) + " et al."
    return " et ".join(family(n) for n in names)


rows = []
for i, key in enumerate(order, 1):
    e = entries[key]
    state = "à vérifier" if e["check"] else "vérifiée"
    link = f"[lien]({e['link']})" if e["link"] else "—"
    rows.append(f"| [{i}] | {authors(e['author'])} ({e['year']}) | {clean(e['title'])} | {clean(e['venue'])} | "
                f"{link} | {', '.join(sections[key])} | {state} |")

header = """# Sources du paper

Fichier généré par `sources/generer_sources.py` à partir de `paper/references.bib` et de `paper/main.tex` : ne pas l'éditer à la main.

- **N°** : numéro dans la bibliographie IEEE (ordre de première citation).
- **Cité en** : sections du paper où la source est utilisée.
- **État** : « vérifiée » = métadonnées (auteurs, titre, lieu, année) contrôlées contre la page de l'éditeur ou d'arXiv pendant la préparation du paper, sans doute connu ; « à vérifier » = une métadonnée reste incertaine, décrite par le commentaire `% CHECK` qui suit l'entrée dans le `.bib`.

| N° | Auteurs (année) | Titre | Lieu | Lien | Cité en | État |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
"""
todo = [f"[{order.index(k) + 1}] {k}" for k in order if entries[k]["check"]]
footer = f"\n\n{len(order)} sources citées ; {len(todo)} à vérifier : {', '.join(todo) if todo else 'aucune'}.\n"
(ROOT / "sources" / "SOURCES.md").write_text(header + "\n".join(rows) + footer, encoding="utf-8")
print(f"{len(order)} sources, {len(todo)} à vérifier")
