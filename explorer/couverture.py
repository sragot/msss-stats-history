#!/usr/bin/env python3
"""Mesure la couverture d'un gabarit : quelle part des cellules des CSV a un libellé.

Usage :
    python3 explorer/couverture.py explorer/gabarits/2024-2025.json 2024-2025 [--detail]
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "explorer" / "as485.sqlite"


def index_gabarit(g: dict):
    """(page, ligne) -> bloc ; renvoie aussi les pages connues."""
    rows = {}
    for code, page in g["pages"].items():
        for b in page["blocs"]:
            for ln in b["lignes"]:
                rows.setdefault((code, int(ln)), b)
    return rows


def couverture(g: dict, annee: str, con: sqlite3.Connection):
    rows = index_gabarit(g)
    cells = con.execute("SELECT DISTINCT page_code, ligne, colonne FROM valeurs WHERE annee=?",
                        (annee,)).fetchall()
    stats = defaultdict(lambda: [0, 0, 0, 0])   # page -> [cellules, page ok, ligne ok, colonne ok]
    manques = defaultdict(set)
    alias = g.get("alias", {})
    for page, ligne, col in cells:
        s = stats[page]
        page = alias.get(page, page)
        s[0] += 1
        if page not in g["pages"]:
            manques[page].add("page absente")
            continue
        s[1] += 1
        b = rows.get((page, ligne))
        if b is None:
            manques[page].add(f"L{ligne}")
            continue
        s[2] += 1
        if str(col) in b["colonnes"] and b["colonnes"][str(col)]:
            s[3] += 1
        else:
            manques[page].add(f"L{ligne}C{col}")
    return stats, manques


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gabarit")
    ap.add_argument("annees", nargs="+")
    ap.add_argument("--detail", action="store_true")
    a = ap.parse_args()
    g = json.loads(Path(a.gabarit).read_text(encoding="utf-8"))
    con = sqlite3.connect(DB)
    for annee in a.annees:
        stats, manques = couverture(g, annee, con)
        tot = [sum(s[i] for s in stats.values()) for i in range(4)]
        print(f"{annee}: {tot[0]} cellules ; page connue {tot[1]/tot[0]:.0%}, "
              f"ligne connue {tot[2]/tot[0]:.0%}, colonne connue {tot[3]/tot[0]:.0%}")
        if a.detail:
            for page in sorted(manques, key=lambda p: (len(p), p)):
                m = sorted(manques[page])
                print(f"   page {page}: {stats[page][0]} cellules, manque {len(m)} : {' '.join(m[:15])}")


if __name__ == "__main__":
    main()
