#!/usr/bin/env python3
"""Reprend des rapports PDF les pages du CSV 2023-2024 dont les numéros de ligne sont perdus.

Dans le CSV publié, sur les pages 9, 11, 13, 13-1, 13-2, 14 et 15, chaque ligne d'un groupe
reçoit les valeurs de toutes les lignes du groupe (et les pages 14 et 15 sont croisées entre
elles). Les PDF par établissement, eux, sont lisibles. Ce script :
  1. lit ces pages dans les 19 PDF ;
  2. vérifie, pour chaque établissement et colonne, que l'ensemble des valeurs lues dans le PDF
     est exactement l'ensemble des valeurs du CSV (pages 14 et 15 ensemble) ;
  3. écrit explorer/corrections/2023-2024_pdf.csv, que build_db.py substitue au CSV pour ces pages.

Usage :
    python3 explorer/recuperer_2023_2024.py     # puis python3 explorer/build_db.py
"""
from __future__ import annotations

import csv
import sqlite3
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from valeurs_pdf import etab_du_fichier, lire_pdf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "explorer" / "as485.sqlite"
OUT = ROOT / "explorer" / "corrections" / "2023-2024_pdf.csv"
ANNEE = "2023-2024"
PAGES = ["9", "11", "13", "13-1", "13-2", "14", "15"]
GROUPE = {"14": "14+15", "15": "14+15"}   # pages croisées entre elles dans le CSV


def main():
    files = sorted((ROOT / "AS485" / ANNEE).glob("*.pdf"))
    with ProcessPoolExecutor() as ex:
        lus = dict(zip(files, ex.map(lire_pdf, files)))
    con = sqlite3.connect(DB)
    lignes, problemes, ok = [], [], 0
    for f, pdf in lus.items():
        etab = etab_du_fichier(f)
        csv_ens, pdf_ens = defaultdict(set), defaultdict(set)
        for p, c, v in con.execute("SELECT page_code, colonne, valeur FROM valeurs WHERE annee=? AND no_etab=? "
                                   f"AND page_code IN ({','.join('?' * len(PAGES))})", (ANNEE, etab, *PAGES)):
            if v:
                csv_ens[(GROUPE.get(p, p), c)].add(round(v, 2))
        for (p, l, c), (v, texte) in sorted(pdf.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
            if p not in PAGES:
                continue
            # le PDF arrondit l'affichage : reprendre la valeur exacte du CSV si elle est unique
            dec = len(texte.replace(",", ".").partition(".")[2])
            proches = [x for x in csv_ens[(GROUPE.get(p, p), c)]
                       if x != v and abs(x - v) <= 0.5 * 10 ** -dec + 1e-9]
            if v and round(v, 2) not in csv_ens[(GROUPE.get(p, p), c)] and len(proches) == 1:
                v = proches[0]
            lignes.append((ANNEE, etab, p, l, c, v, texte, f.relative_to(ROOT).as_posix()))
            if v:
                pdf_ens[(GROUPE.get(p, p), c)].add(round(v, 2))
        for k in set(csv_ens) | set(pdf_ens):
            if csv_ens[k] == pdf_ens[k]:
                ok += 1
            else:
                problemes.append((etab, *k, sorted(csv_ens[k] - pdf_ens[k]), sorted(pdf_ens[k] - csv_ens[k])))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["exercice", "no_etab", "page", "ligne", "colonne", "valeur", "texte_pdf", "pdf"])
        w.writerows(lignes)
    print(f"{len(lignes)} cellules écrites dans {OUT.relative_to(ROOT)} ; "
          f"{ok} colonnes concordent avec le CSV, {len(problemes)} non")
    for p in problemes[:20]:
        print("  écart", p)
    return ok, problemes


if __name__ == "__main__":
    main()
