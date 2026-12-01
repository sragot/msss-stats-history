#!/usr/bin/env python3
"""Unité de chaque cellule des gabarits AS-485, déduite des libellés.

Sources : les notes explicatives du MSSS (AS485/*/…EXPLICATIONS.pdf) précisent que les délais
moyens et médians d'attente et la durée moyenne de séjour sont « en jours », que les HPS sont des
heures de prestation de services, que le taux d'occupation est « exprimé en pourcentage » et
qu'une présence « correspond à une période d'une demi-journée ». Les autres cellules comptent des
usagers (ou des places, dossiers, demandes) selon le libellé de la ligne, de la colonne, du bloc ou
de la page, dans cet ordre de priorité.

Usage :
    python3 explorer/unites.py        # résumé des unités par famille et par page
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _n(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c))


# (motif, unité) : le premier motif trouvé gagne, d'abord dans la ligne et la colonne
REGLES = [
    (r"code de l'installation|nom de l'installation", ""),  # identifiants, pas des quantités
    (r"taux", "%"),
    (r"\bdelai|duree moyenne|duree de sejour|moyenne de sejour|jours d'attente|\ben jours\b|nombre de jours\b(?!-)",
     "jours"),
    (r"\bhps\b|heures? de prestation", "heures (HPS)"),
    (r"jours?[- ]*presences?|jours\s*-\s*$", "jours-présence"),
    (r"\bpresences?\b", "présences (demi-journées)"),
    (r"\bdossiers?\b", "dossiers"),
    (r"\bdeparts?\b|\bdeces\b|\badmissions?\b|usagers?|personnes?|clients?|clientele|inscrits?|desservis",
     "usagers"),
    (r"\bplaces?\b|\blits?\b", "places"),
    (r"\bdemandes?\b", "demandes"),
]


CLASSE_DUREE = re.compile(r"^\W*\d+\s*(?:a|-)\s*\d+\s*jours|^\W*\d+\s*jours et plus")
SEXE = re.compile(r"masculin|feminin|hommes|femmes")


def unite(page_titre, bloc, ligne, colonne):
    """Unité d'une cellule. Ligne et colonne ensemble d'abord, puis le bloc, puis la page."""
    nl, nc = _n(ligne), _n(colonne)
    # classes de durée de séjour (« 0 à 45 jours ») : on y compte des départs, donc des usagers
    if CLASSE_DUREE.search(nl):
        return "usagers"
    # répartition par sexe : des usagers, sauf si la colonne dit autre chose
    if SEXE.search(nl):
        for motif, u in REGLES:
            if re.search(motif, nc):
                return u
        return "usagers"
    for texte in (f"{ligne} | {colonne}", bloc, page_titre):
        t = _n(texte)
        for motif, u in REGLES:
            if re.search(motif, t):
                return u
    return "usagers"


def unites_gabarit(g):
    """{page: {"ligne.colonne": unité}} pour un gabarit."""
    out = {}
    for code, p in g["pages"].items():
        d = out[code] = {}
        for b in p["blocs"]:
            for ln, info in b["lignes"].items():
                for col, entete in b["colonnes"].items():
                    d[f"{ln}.{col}"] = unite(p.get("titre"), b.get("titre"),
                                             f"{info.get('libelle') or ''} {info.get('groupe') or ''}", entete)
    return out


def main():
    for f in sorted((ROOT / "explorer" / "gabarits").glob("*.json")):
        g = json.loads(f.read_text(encoding="utf-8"))
        u = unites_gabarit(g)
        print("==", g["famille"])
        for code in u:
            c = Counter(u[code].values())
            if c:
                print(f"  {code:5} {dict(c)}")


if __name__ == "__main__":
    main()
