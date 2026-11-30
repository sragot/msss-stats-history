#!/usr/bin/env python3
"""Corrige les totaux de délais additionnés au lieu d'être une moyenne ou une médiane.

Une ligne « Délai moyen » ou « Délai médian » dont la colonne Total dépasse toutes les colonnes
d'âge est impossible : une moyenne (ou une médiane) d'ensemble ne peut pas dépasser la plus grande
des moyennes (ou médianes) de groupe. Le formulaire a additionné les groupes.

Correction, d'après la façon dont les établissements sans erreur remplissent le total :
  - délai moyen  : moyenne pondérée par la ligne « Nombre de personnes » du même bloc
                   (c'est le calcul de ~90 % des totaux corrects) ;
  - délai médian : la médiane réelle ne peut pas être recalculée ; on prend la médiane des
                   médianes des groupes (approximation, signalée comme telle).

Écrit les lignes dans explorer/corrections/valeurs.csv (les corrections manuelles déjà présentes
sur d'autres cellules sont gardées). Relancer ensuite build_db.py.

Usage :
    python3 explorer/corriger_totaux.py
"""
from __future__ import annotations

import csv
import json
import sqlite3
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "explorer" / "as485.sqlite"
FICHIER = ROOT / "explorer" / "corrections" / "valeurs.csv"
CHAMPS = ["exercice", "no_etab", "page", "ligne", "colonne", "valeur", "valeur_publiee", "note"]


def fmt(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",").replace(",00", "")


def main():
    con = sqlite3.connect(DB)
    fam = {}
    for f in (ROOT / "explorer" / "gabarits").glob("*.json"):
        g = json.loads(f.read_text(encoding="utf-8"))
        for a in g["annees"]:
            fam[a] = g

    def ligne(a, e, p, l):
        return {c: v for c, v in con.execute(
            "SELECT colonne, valeur FROM cellules_brutes WHERE annee=? AND no_etab=? AND page_code=? AND ligne=?",
            (a, e, p, l)) if v is not None}

    nouvelles = []
    for a, g in sorted(fam.items()):
        for code, page in g["pages"].items():
            for b in page["blocs"]:
                tot = [int(k) for k, v in b["colonnes"].items() if v and v.lower().startswith("total")]
                if not tot:
                    continue
                tc = tot[0]
                compte = None
                for ln, info in sorted(b["lignes"].items(), key=lambda kv: int(kv[0])):
                    lab = (info["libelle"] or "").lower()
                    if "nombre" in lab:
                        compte = int(ln)
                        continue
                    sorte = "moyen" if "moyen" in lab else "médian" if "médian" in lab else None
                    if not sorte:
                        continue
                    for (e,) in con.execute("SELECT DISTINCT no_etab FROM cellules_brutes WHERE annee=? "
                                            "AND page_code=?", (a, code)).fetchall():
                        m = ligne(a, e, code, int(ln))
                        T = m.get(tc)
                        groupes = {k: v for k, v in m.items() if k < tc and v and v > 0}
                        if T is None or len(groupes) < 2 or T <= max(groupes.values()) * 1.01:
                            continue
                        n = ligne(a, e, code, compte) if compte else {}
                        if sorte == "moyen":
                            poids = {k: n.get(k, 0) for k in groupes}
                            if sum(poids.values()) <= 0:
                                continue
                            val = round(sum(poids[k] * groupes[k] for k in groupes) / sum(poids.values()), 2)
                            note = (f"Total publié = somme des délais moyens des groupes d'âge ({fmt(T)}). "
                                    f"Corrigé : moyenne pondérée par le nombre de personnes (ligne {compte}).")
                        else:
                            val = round(statistics.median(groupes.values()), 2)
                            note = (f"Total publié = somme des délais médians des groupes d'âge ({fmt(T)}). "
                                    "Corrigé (approximation) : médiane des médianes des groupes ; la médiane "
                                    "réelle ne peut pas être recalculée.")
                        nouvelles.append({"exercice": a, "no_etab": e, "page": code, "ligne": ln, "colonne": tc,
                                          "valeur": val, "valeur_publiee": T, "note": note})

    cles = {(r["exercice"], r["no_etab"], r["page"], str(r["ligne"]), str(r["colonne"])) for r in nouvelles}
    anciennes = []
    if FICHIER.exists():
        with open(FICHIER, encoding="utf-8") as fh:
            anciennes = [r for r in csv.DictReader(fh, delimiter=";")
                         if (r["exercice"], r["no_etab"], r["page"], r["ligne"], r["colonne"]) not in cles]
    with open(FICHIER, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CHAMPS, delimiter=";")
        w.writeheader()
        w.writerows(anciennes + nouvelles)
    print(f"{len(nouvelles)} totaux corrigés ; {len(anciennes)} autres corrections gardées")
    for r in nouvelles[:6]:
        print(" ", r["exercice"], r["no_etab"], r["page"], r["ligne"], r["valeur_publiee"], "->", r["valeur"])


if __name__ == "__main__":
    main()
