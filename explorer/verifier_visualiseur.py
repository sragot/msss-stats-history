#!/usr/bin/env python3
"""Tire au hasard des cellules de la base (établissement, région, Québec ; tous les exercices)
et vérifie que le visualiseur affiche la même valeur, à la bonne ligne et colonne.

Nécessite Node et Playwright (Chromium). Usage :
    python3 explorer/verifier_visualiseur.py [--n 40] [--graine 20261130]
"""
from __future__ import annotations

import argparse
import json
import random
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "explorer"))
from build_site import poids_gabarit  # noqa: E402
DB = ROOT / "explorer" / "as485.sqlite"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40, help="cellules d'établissement par exercice")
    ap.add_argument("--graine", type=int, default=20261130)
    a = ap.parse_args()
    random.seed(a.graine)
    con = sqlite3.connect(DB)
    s = []
    # cellules pondérées (moyennes, médianes) : pas des sommes aux portées région et Québec, exclues ici
    ponderees = {}
    for f in (ROOT / "explorer" / "gabarits").glob("*.json"):
        g = json.loads(f.read_text(encoding="utf-8"))
        p = poids_gabarit(g)
        alias = g.get("alias", {})
        for a_ in g["annees"]:
            ponderees[a_] = {(code, int(l)) for code in p for l in p[code]} | \
                {(src, int(l)) for src, dst in alias.items() if dst in p for l in p[dst]}
    for (annee,) in con.execute("SELECT annee FROM annees ORDER BY annee").fetchall():
        rows = con.execute("SELECT no_etab, page_code, ligne, colonne, valeur FROM cellules WHERE annee=? "
                           "AND ambigu=0 AND valeur IS NOT NULL", (annee,)).fetchall()
        s += [("etab", annee, *r) for r in random.sample(rows, a.n)]
        reg = con.execute("SELECT e.rss, c.page_code, c.ligne, c.colonne, SUM(c.valeur) FROM cellules c "
                          "JOIN etablissements e USING (no_etab) WHERE annee=? GROUP BY 1,2,3,4 "
                          "HAVING SUM(ambigu)=0", (annee,)).fetchall()
        reg = [r for r in reg if (r[1], r[2]) not in ponderees.get(annee, ())]
        s += [("region", annee, *r) for r in random.sample(reg, a.n // 4)]
        qc = con.execute("SELECT '', page_code, ligne, colonne, SUM(valeur) FROM cellules WHERE annee=? "
                         "GROUP BY 2,3,4 HAVING SUM(ambigu)=0", (annee,)).fetchall()
        qc = [r for r in qc if (r[1], r[2]) not in ponderees.get(annee, ())]
        s += [("quebec", annee, *r) for r in random.sample(qc, a.n // 4)]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(s, fh)
    out = subprocess.run(["node", str(ROOT / "explorer" / "site" / "verifier.js"), fh.name],
                         capture_output=True, text=True, check=True).stdout
    r = json.loads(out)
    print(f"{r['ok']} cellules sur {r['total']} affichées correctement")
    for k in r["ko"]:
        print("  écart", k)


if __name__ == "__main__":
    main()
