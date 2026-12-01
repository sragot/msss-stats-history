#!/usr/bin/env python3
"""Rapport de validation de la base : explorer/validation/RAPPORT.md

1. Stats.xlsx : toutes les cellules des onglets 2010-2023 contre les CSV publiés.
2. PDF remplis : toutes les cellules lisibles des rapports par établissement contre la base
   (texte pour 2014-2015, 2020-2022, 2023-2025 ; OCR pour 2022-2023, en cache).
3. Valeurs aberrantes : colonne « Total » d'une ligne de délai, durée ou taux plus grande que
   toutes les colonnes de la ligne (le total a été additionné au lieu d'être une moyenne).

Usage :
    python3 explorer/valider.py
"""
from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import valider_pdf  # noqa: E402
import valider_stats_xlsx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "explorer" / "as485.sqlite"
OUT = ROOT / "explorer" / "validation"


def n(x):
    return f"{x:,}".replace(",", " ")


def aberrations(con):
    """Lignes de délai/durée/taux dont le total dépasse toutes les colonnes."""
    fam = {}
    for f in (ROOT / "explorer" / "gabarits").glob("*.json"):
        g = json.loads(f.read_text(encoding="utf-8"))
        for a in g["annees"]:
            fam[a] = g
    noms = dict(con.execute("SELECT no_etab, nom FROM etablissements"))
    res = []
    for a, g in sorted(fam.items()):
        for code, p in g["pages"].items():
            for b in p["blocs"]:
                tot = [k for k, v in b["colonnes"].items() if v and v.lower().startswith("total")]
                for ln, info in b["lignes"].items():
                    lab = (info["libelle"] or "").lower()
                    if not any(w in lab for w in ("délai", "moyen", "médian", "durée", "taux")):
                        continue
                    for tc in tot:
                        for e, v in con.execute(
                                "SELECT no_etab, valeur FROM cellules_brutes WHERE annee=? AND page_code=? AND ligne=? "
                                "AND colonne=? AND valeur IS NOT NULL",
                                (a, code, int(ln), int(tc))):
                            xs = [x for (x,) in con.execute(
                                "SELECT valeur FROM cellules_brutes WHERE annee=? AND no_etab=? AND page_code=? "
                                "AND ligne=? AND colonne<? AND valeur>0", (a, e, code, int(ln), int(tc)))]
                            if len(xs) >= 2 and v > max(xs) * 1.01:
                                res.append((a, e, noms.get(e, e), code, int(ln), int(tc), v, max(xs),
                                            info["libelle"]))
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    xl, xl_ecarts = valider_stats_xlsx.main()
    par_annee, nb_pdf, pages_lues, ecarts = valider_pdf.main()
    ab = aberrations(con)
    with open(OUT / "aberrations.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["exercice", "no_etab", "etablissement", "page", "ligne", "colonne", "valeur_total",
                    "max_autres_colonnes", "libelle"])
        w.writerows(ab)

    L = ["# Validation de la base AS-485\n",
         "Produit par `explorer/valider.py`. Trois contrôles indépendants de la chaîne CSV → base → visualiseur.\n",
         "## 1. Stats.xlsx (copies des CSV 2010-2023 faites par Samuel)\n",
         "Toutes les cellules, additionnées par établissement et par cellule des deux côtés.\n",
         "| Exercice | Cellules | Identiques | Ambiguës dans la base | Écarts |", "|---|---:|---:|---:|---:|"]
    for a in sorted(xl):
        r = xl[a]
        L.append(f"| {a} | {n(r['cellules'])} | {n(r['identiques'])} | {n(r['ambiguës'])} | {r['écarts']} |")
    L.append("")
    for e in xl_ecarts:
        L.append(f"- Écart : {e[0]}, établissement {e[1]}, page {e[2]}, ligne {e[3]}, colonne {e[4]} : "
                 f"Stats.xlsx = {e[5]:g}, CSV = {e[6]:g}.")
    L.append("\nLes deux écarts sont des corrections faites à la main dans Stats.xlsx : le total des délais "
             "moyen et médian avait été additionné (4 808 = somme des 8 groupes d'âge). Ces cellules font "
             "partie des totaux corrigés de la section 3 (601 y devient 701,94, la moyenne pondérée).\n")
    L.append("Les cellules ambiguës de 2011-2012 et 2012-2013 sont sur la page 1 (plusieurs installations "
             "sur la même ligne).\n")

    L += ["## 2. Rapports PDF remplis\n",
          "Chaque cellule lue dans le PDF d'un établissement est comparée à la même cellule de la base, "
          "avant les corrections ponctuelles de la section 3. "
          "Une case vide du PDF vaut 0. 2022-2023 est lu par OCR (PDF numérisés) : les cellules non lues "
          "ne sont pas comptées, seules les valeurs lues sont comparées.\n",
          "| Exercice | PDF | Identiques | Arrondi d'affichage | Écarts de valeur | Base seulement | PDF seulement |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for a in sorted(par_annee):
        r = par_annee[a]
        ident = r["identiques"] + r["zéro dans le PDF, absent de la base"] + r["zéro dans la base, vide dans le PDF"]
        arr = r["identiques à l'arrondi du PDF"] + r["arrondies à l'entier dans le CSV"]
        L.append(f"| {a} | {nb_pdf[a]} | {n(ident)} | {n(arr)} | {n(r['valeurs différentes'])} "
                 f"| {n(r['dans la base seulement'])} | {n(r['dans le PDF seulement'])} |")
    L += ["",
          "- **Arrondi d'affichage** : le PDF affiche 1 décimale (ou un entier) et le CSV 2 décimales, ou "
          "l'inverse (en 2014-2015, le CSV arrondit les moyennes à l'entier).",
          "- **Écarts de valeur 2022-2023** : lecture OCR ; 59 des 64 sont sur la page 17, où des lignes ont été "
          "mal attribuées par l'OCR. Ils ne sont pas vérifiés un par un ; aucun écart de ce type n'existe "
          "dans les exercices lus en texte.",
          "- **Base seulement / PDF seulement** : surtout des cellules que le lecteur de PDF ne trouve pas "
          "(ligne de total au bas d'une page, liste d'installations des pages 1 et 2).",
          "- **2014-2015** : les pages de détail 5A, 5B, 6A, 6B, 13A et 13B, absentes du CSV publié (seuls les "
          "sommaires 5T, 6T et 13T y sont), sont reprises des PDF (`recuperer_2014_2015.py`) ; pour chaque "
          "établissement, ligne et colonne, A + B = T publié (2 713 cellules, aucun écart).",
          "- **2023-2024** : les pages 9, 11, 13, 13-1, 13-2, 14 et 15 du CSV sont reprises des PDF "
          "(`recuperer_2023_2024.py`) ; la comparaison porte donc sur les autres pages.",
          f"- Détail cellule par cellule : `validation/ecarts_pdf.csv` ({n(len(ecarts))} lignes).\n"]

    L += ["## 3. Totaux de délais additionnés (corrigés)\n",
          "Lignes de délai moyen ou médian dont la colonne « Total » dépasse toutes les colonnes d'âge, ce "
          "qui est impossible pour une moyenne ou une médiane d'ensemble : le total publié est la somme des "
          "groupes (CSV et PDF concordent). `corriger_totaux.py` les remplace dans `corrections/valeurs.csv` : "
          "délai moyen = moyenne pondérée par le nombre de personnes (le calcul observé dans environ 90 % des "
          "totaux corrects) ; délai médian = médiane des médianes des groupes (approximation : la vraie "
          "médiane ne peut pas être recalculée). La valeur publiée reste dans la note de chaque cellule et "
          "dans la table `valeurs`.\n",
          "| Exercice | Établissement | Page | Lignes | Cellules |", "|---|---|---|---|---:|"]
    groupes = {}
    for a, e, nom, p, l, c, v, m, lib in ab:
        groupes.setdefault((a, nom, p), []).append(l)
    for (a, nom, p), ls in groupes.items():
        L.append(f"| {a} | {nom} | {p} | {', '.join(map(str, sorted(set(ls))))} | {len(ls)} |")
    L.append(f"\nListe complète : `validation/aberrations.csv` ({len(ab)} cellules).\n")
    (OUT / "RAPPORT.md").write_text("\n".join(L), encoding="utf-8")
    print("écrit", OUT / "RAPPORT.md")


if __name__ == "__main__":
    main()
