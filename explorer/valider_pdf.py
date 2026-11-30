#!/usr/bin/env python3
"""Compare toutes les cellules des rapports PDF remplis (texte) avec la base SQLite.

Sorties :
    explorer/validation/ecarts_pdf.csv      une ligne par cellule en écart
    (le résumé est imprimé ; valider.py l'intègre au rapport)

Usage :
    python3 explorer/valider_pdf.py
"""
from __future__ import annotations

import csv
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from valeurs_pdf import etab_du_fichier, lire_pdf, lire_pdf_ocr  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "explorer" / "as485.sqlite"
OUT = ROOT / "explorer" / "validation"


def pdfs():
    for d in sorted((ROOT / "AS485").iterdir()):
        for f in sorted(d.glob("*.pdf")):
            if "FORMULAIRE" in f.name or "EXPLICATIONS" in f.name:
                continue
            yield d.name, f


CACHE = ROOT / "explorer" / "validation" / "cache_ocr"


def lire(args):
    """PDF texte : pdfplumber. PDF numérisés (2022-2023) : OCR, mis en cache (long : ~2 min par PDF)."""
    annee, f = args
    if annee != "2022-2023":
        return annee, f, lire_pdf(f)
    cache = CACHE / (f.stem + ".json")
    if cache.exists():
        brut = json.loads(cache.read_text(encoding="utf-8"))
        return annee, f, {(p, int(l), int(c)): tuple(v) for p, l, c, v in brut}
    v = lire_pdf_ocr(f)
    CACHE.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps([(p, l, c, list(x)) for (p, l, c), x in v.items()]), encoding="utf-8")
    return annee, f, v


def comparer(con, annee, etab, pdf):
    db = {}
    amb = {}
    for p, l, c, v, a in con.execute("SELECT page_code, ligne, colonne, valeur, ambigu FROM cellules_brutes "
                                     "WHERE annee=? AND no_etab=?", (annee, etab)):
        (amb if a else db)[(p, l, c)] = v
    pages = {k[0] for k in pdf}
    res = Counter()
    ecarts = []
    for k in sorted(set(pdf) | {k for k in db if k[0] in pages}):
        if k in amb:
            continue
        pt = pdf.get(k)
        pv, dv = (pt[0] if pt else None), db.get(k)
        if pv is not None and pv >= 1e7:      # numéros d'installation (page 1)
            continue
        if pv is not None and dv is not None:
            dec = len(pt[1].replace(",", ".").partition(".")[2])
            if abs(pv - dv) < 1e-6:
                res["identiques"] += 1
            elif abs(dv - pv) <= 0.5 * 10 ** -dec + 1e-9 and dv != round(dv):
                res["identiques à l'arrondi du PDF"] += 1
            elif abs(round(pv, 2) - dv) < 1e-6:          # PDF plus précis que le CSV (2 décimales)
                res["identiques à l'arrondi du PDF"] += 1
            elif dv == round(dv) and pv != round(pv) and abs(dv - pv) <= 0.5 + 1e-9:
                res["arrondies à l'entier dans le CSV"] += 1
            else:
                res["valeurs différentes"] += 1
                ecarts.append((annee, etab, *k, pv, dv, "valeurs différentes"))
        elif pv is not None:
            if pv == 0:
                res["zéro dans le PDF, absent de la base"] += 1
            else:
                res["dans le PDF seulement"] += 1
                ecarts.append((annee, etab, *k, pv, "", "dans le PDF seulement"))
        else:
            if dv == 0:
                res["zéro dans la base, vide dans le PDF"] += 1
            else:
                res["dans la base seulement"] += 1
                ecarts.append((annee, etab, *k, "", dv, "dans la base seulement"))
    # cellules ambiguës : la valeur est-elle dans le PDF, et les valeurs du CSV s'y retrouvent-elles ?
    recup = []
    for k in amb:
        res["ambiguës"] += 1
        if k in pdf:
            res["ambiguës lues dans le PDF"] += 1
            recup.append((annee, etab, *k, pdf[k][0]))
    return res, ecarts, recup, pages


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = list(pdfs())
    if len(sys.argv) > 1:                       # filtre facultatif : sous-chaîne du chemin
        jobs = [j for j in jobs if any(a in str(j[1]) for a in sys.argv[1:])]
    with ProcessPoolExecutor() as ex:
        lus = list(ex.map(lire, jobs))
    con = sqlite3.connect(DB)
    par_annee = defaultdict(Counter)
    tous_ecarts, toute_recup = [], []
    nb_pdf = Counter()
    pages_lues = defaultdict(set)
    for annee, f, pdf in lus:
        etab = etab_du_fichier(f)
        res, ecarts, recup, pages = comparer(con, annee, etab, pdf)
        par_annee[annee] += res
        nb_pdf[annee] += 1
        pages_lues[annee] |= pages
        tous_ecarts += ecarts
        toute_recup += recup
    with open(OUT / "ecarts_pdf.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["exercice", "no_etab", "page", "ligne", "colonne", "valeur_pdf", "valeur_base", "type"])
        w.writerows(tous_ecarts)
    for annee in sorted(par_annee):
        print(annee, nb_pdf[annee], "PDF", dict(par_annee[annee]))
    return par_annee, nb_pdf, pages_lues, tous_ecarts


if __name__ == "__main__":
    main()
