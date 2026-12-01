#!/usr/bin/env python3
"""Reprend des rapports PDF les pages de détail 2014-2015 absentes du CSV publié.

Le CSV 2014-2015 ne contient que les sommaires 5T, 6T et 13T ; les pages de détail par
déficience (5A, 5B : internat DI et TSA ; 6A, 6B : foyer de groupe DI et TSA ; 13A, 13B :
intégration au travail DI et TSA) sont seulement dans les PDF par établissement. Ce script :
  1. lit ces pages dans les 24 PDF ;
  2. vérifie, pour chaque établissement, ligne et colonne, que A + B = T, où T est le sommaire
     publié dans le CSV ;
  3. écrit explorer/corrections/2014-2015_pdf.csv, que build_db.py ajoute à la base.

Usage :
    python3 explorer/recuperer_2014_2015.py     # puis python3 explorer/build_db.py
"""
from __future__ import annotations

import csv
import sqlite3
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from valeurs_pdf import etab_du_fichier, lire_pdf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "explorer" / "as485.sqlite"
OUT = ROOT / "explorer" / "corrections" / "2014-2015_pdf.csv"
ANNEE = "2014-2015"
DETAIL = {"5T": ("5A", "5B"), "6T": ("6A", "6B"), "13T": ("13A", "13B")}


def main():
    files = [f for f in sorted((ROOT / "AS485" / ANNEE).glob("*.pdf"))
             if "FORMULAIRE" not in f.name and "EXPLICATIONS" not in f.name]
    with ProcessPoolExecutor() as ex:
        lus = dict(zip(files, ex.map(lire_pdf, files)))
    con = sqlite3.connect(DB)
    sommaires = {(e, p, l, c): v for e, p, l, c, v in con.execute(
        "SELECT no_etab, page_code, ligne, colonne, valeur FROM valeurs WHERE annee=? AND page_code IN "
        f"({','.join('?' * len(DETAIL))})", (ANNEE, *DETAIL))}
    pages = {p for ab in DETAIL.values() for p in ab}
    lignes, bilan, ecarts, sans_sommaire = [], Counter(), [], set()
    for f, pdf in lus.items():
        e = etab_du_fichier(f)
        for (p, l, c), (v, texte) in sorted(pdf.items()):
            if p in pages:
                lignes.append((ANNEE, e, p, l, c, v, texte, f.relative_to(ROOT).as_posix()))
        for t, (a, b) in DETAIL.items():
            if not any(k[0] == e and k[1] == t for k in sommaires):
                if any(k[0] in (a, b) for k in pdf):
                    sans_sommaire.add((e, t))
                continue
            cles = {(l, c) for (p, l, c) in pdf if p in (a, b)} | {
                (l, c) for (e2, p, l, c) in sommaires if e2 == e and p == t}
            for l, c in cles:
                s = sum((pdf.get((p, l, c)) or (0, ""))[0] or 0 for p in (a, b))
                tv = sommaires.get((e, t, l, c)) or 0
                if abs(s - tv) < 0.01:
                    bilan["A + B = T"] += 1
                else:
                    bilan["écart"] += 1
                    ecarts.append((e, t, l, c, s, tv))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["exercice", "no_etab", "page", "ligne", "colonne", "valeur", "texte_pdf", "pdf"])
        w.writerows(lignes)
    print(f"{len(lignes)} cellules écrites dans {OUT.relative_to(ROOT)} ; {dict(bilan)}")
    for x in sorted(sans_sommaire):
        print("  pages de détail sans sommaire dans le CSV ni le PDF :", x)
    for x in ecarts[:20]:
        print("  écart", x)
    return bilan, ecarts, sans_sommaire


if __name__ == "__main__":
    main()
