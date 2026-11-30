#!/usr/bin/env python3
"""Compare toutes les cellules des onglets de données de AS485/Stats.xlsx (copies des CSV 2010-2023
faites par Samuel) avec la base. Les valeurs sont additionnées par cellule et par établissement
de la même façon des deux côtés ; les cellules ambiguës de la base sont comptées à part.

Usage :
    python3 explorer/valider_stats_xlsx.py
"""
from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "explorer" / "as485.sqlite"
PLC = re.compile(r"^P0*(\w+?)(?:-(\d+))?L(\d+)C(\d+)$")


def main():
    wb = openpyxl.load_workbook(ROOT / "AS485" / "Stats.xlsx", read_only=True, data_only=True)
    con = sqlite3.connect(DB)
    resultats, ecarts = {}, []
    for ws in wb.worksheets:
        if not re.match(r"^\d{4}-\d{4}$", ws.title):
            continue
        annee = ws.title
        rows = ws.iter_rows(values_only=True)
        h = list(next(rows))
        ix = {k: h.index(k) for k in h if k}
        etab_col = "NoEtablissement" if "NoEtablissement" in ix else "CorrespEtabInstal"
        xl = defaultdict(float)
        for r in rows:
            if r[0] is None:
                continue
            m = PLC.match(str(r[ix["PLC"]]))       # la colonne « P » est vide pour 4A, 13T…
            code = m.group(1) + ("-" + m.group(2) if m.group(2) and m.group(2) != "0" else "")
            try:
                xl[(str(r[ix[etab_col]]), code, int(m.group(3)), int(m.group(4)))] += float(r[ix["Chiffre"]])
            except (TypeError, ValueError):
                continue
        # valeurs publiées (CSV), avant corrections, pour comparer à l'identique
        db = {(e, p, l, c): (v, a) for e, p, l, c, v, a in con.execute(
            "SELECT no_etab, page_code, ligne, colonne, valeur, ambigu FROM cellules_brutes WHERE annee=?",
            (annee,))}
        r = {"cellules": len(xl), "identiques": 0, "ambiguës": 0, "écarts": 0,
             "absentes de la base": 0, "absentes de Stats.xlsx": sum(1 for k in db if k not in xl)}
        for k, v in xl.items():
            if k not in db:
                r["absentes de la base"] += 1
            elif db[k][1]:
                r["ambiguës"] += 1
            elif abs((db[k][0] or 0) - v) < 1e-6:
                r["identiques"] += 1
            else:
                r["écarts"] += 1
                ecarts.append((annee, *k, v, db[k][0]))
        resultats[annee] = r
    for a in sorted(resultats):
        print(a, resultats[a])
    for e in ecarts:
        print("écart", e)
    return resultats, ecarts


if __name__ == "__main__":
    main()
