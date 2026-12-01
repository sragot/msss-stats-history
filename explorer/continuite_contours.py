#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Produit explorer/docs/continuite-tableaux.md à partir de
 explorer/datasets/contours/observations.csv (seul fichier lu ; les xlsx ne sont pas relus).

Pour la vue D (toutes dépenses) et la vue B (SAD) : tableau exercice × programme du total
Québec (total du fichier et somme des régions, en $), puis variations d'un exercice à l'autre
en %, avec les variations entre 2015-2016 et 2016-2017 et hors de ±25 % mises en gras.
Même tableau pour les régions 06 Montréal, 03 Capitale-Nationale et 12 Chaudière-Appalaches.
Sans interprétation.

Usage :
    python3 explorer/continuite_contours.py

Licence : MIT (voir LICENSE à la racine du dépôt). Données sous CC BY 4.0 (© Samuel Ragot).
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OBSERVATIONS = ROOT / "explorer" / "datasets" / "contours" / "observations.csv"
SORTIE = ROOT / "explorer" / "docs" / "continuite-tableaux.md"

EXERCICES = [f"{a}-{b}" for a, b in zip(range(2013, 2025), range(2014, 2026))]
REGIONS = [("06", "Montréal"), ("03", "Capitale-Nationale"), ("12", "Chaudière-Appalaches")]
SEUIL = 25.0  # variation mise en évidence au-delà de ±25 %


def fr(v) -> str:
    """Nombre en français : espaces comme séparateurs de milliers, virgule décimale."""
    return f"{v:,.2f}".replace(",", " ").replace(".", ",")


def fr_pct(v) -> str:
    return f"{v:+.1f} %".replace(".", ",")


def charger() -> list:
    with open(OBSERVATIONS, encoding="utf-8") as f:
        return [{**r, "valeur": float(r["valeur"])} for r in csv.DictReader(f, delimiter=";")]


def selectionner(obs, vue, rss=None, total_fichier=False):
    """Retient une valeur par (exercice, programme).
    rss donné : lignes de cette région ; total_fichier=True : lignes « Québec » avec
    est_total_fichier=oui (total du fichier) ; sinon (rss=None, total_fichier=False) :
    somme des lignes RSS (somme des régions). Dans tous les cas, la mesure « GRAND TOTAL »
    prime quand elle existe (vue B blocs-lignes), sinon « depense »."""
    groupes = {}
    for o in obs:
        if o["vue"] != vue:
            continue
        if total_fichier:
            if o["territoire"] != "Québec" or o["est_total_fichier"] != "oui":
                continue
        elif rss is not None:
            if o["rss"] != rss:
                continue
        elif not o["rss"]:
            continue
        groupes.setdefault((o["exercice"], o["programme"]), []).append(o)
    out = {}
    for cle, liste in groupes.items():
        if rss is None and not total_fichier:
            gt = [o["valeur"] for o in liste if o["mesure"] == "GRAND TOTAL"]
            if gt:
                out[cle] = sum(gt)
            else:
                out[cle] = sum(o["valeur"] for o in liste if o["mesure"] == "depense")
        else:
            gt = [o for o in liste if o["mesure"] == "GRAND TOTAL"]
            out[cle] = (gt or liste)[0]["valeur"]
    return out


def programmes_ordonnes(obs, vue) -> list:
    vus = []
    for o in obs:
        if o["vue"] == vue and o["programme"] not in vus:
            vus.append(o["programme"])
    return vus


def tableau(titre, programmes, donnees, variation=False) -> list:
    """Tableau markdown, exercices en colonnes ; en variation, gras si rupture
    2015-2016 → 2016-2017 ou variation hors de ±25 %."""
    l = [f"### {titre}", "",
         "| Programme | " + " | ".join(EXERCICES) + " |",
         "|---|" + "---|" * len(EXERCICES)]
    for p in programmes:
        cells = []
        for k, ex in enumerate(EXERCICES):
            v = donnees.get((ex, p))
            if v is None:
                cells.append("—")
                continue
            if not variation:
                cells.append(fr(v))
                continue
            prev = donnees.get((EXERCICES[k - 1], p)) if k > 0 else None
            if not prev:
                cells.append("n/d")
                continue
            var = (v - prev) / prev * 100
            txt = fr_pct(var)
            if (EXERCICES[k - 1], ex) == ("2015-2016", "2016-2017") or abs(var) > SEUIL:
                txt = f"**{txt}**"
            cells.append(txt)
        l.append(f"| {p or 'TOTAL (GRAND TOTAL)'} | " + " | ".join(cells) + " |")
    return l


def section_vue(obs, vue, titre) -> list:
    l = [f"## {titre}", ""]
    programmes = programmes_ordonnes(obs, vue)
    total_fichier = selectionner(obs, vue, total_fichier=True)
    somme_regions = selectionner(obs, vue)
    l += tableau("Total Québec — total du fichier (en $)", programmes, total_fichier)
    l += ["", ""]
    l += tableau("Total Québec — somme des régions (en $)", programmes, somme_regions)
    l += ["", ""]
    l += tableau("Variations d'un exercice à l'autre (en %, sur le total du fichier) — "
                 "**gras** = entre 2015-2016 et 2016-2017 ou hors de ±25 %",
                 programmes, total_fichier, variation=True)
    l += [""]
    for rss, nom in REGIONS:
        region = selectionner(obs, vue, rss=rss)
        l += tableau(f"RSS {rss} {nom} — par exercice et programme (en $)", programmes, region)
        l += ["", ""]
        l += tableau(f"RSS {rss} {nom} — variations (en %) — **gras** = entre 2015-2016 et "
                     f"2016-2017 ou hors de ±25 %", programmes, region, variation=True)
        l += [""]
    return l


def main():
    obs = charger()
    l = ["# Continuité des tableaux — Contours financiers (vues B et D)", "",
         "Généré par `explorer/continuite_contours.py` à partir de "
         "`explorer/datasets/contours/observations.csv`. Montants en dollars courants ($). "
         "Sans interprétation.", ""]
    l += section_vue(obs, "D", "Vue D — dépenses par programme × région")
    l += ["---", ""]
    l += section_vue(obs, "B", "Vue B — SAD par programme × région")
    SORTIE.write_text("\n".join(l).rstrip() + "\n", encoding="utf-8")
    print(f"{SORTIE} écrit ({len(obs)} observations lues)")


if __name__ == "__main__":
    main()
