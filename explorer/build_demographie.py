#!/usr/bin/env python3
"""Exporte les données de population pour la page démographique du visualiseur (explorer/site/demographie.html).

Entrée  : explorer/demographie/population_isq.csv
          Institut de la statistique du Québec, « Estimations de la population et indicateurs d'accroissement
          des régions administratives, Québec, 1er juillet 1986 à 2025 » (fichier complet du 14 janvier 2026),
          années 2011 à 2025 (r : révisée, p : provisoire).

Sortie  : explorer/site/data/population.js. Le namespace global du fichier est le
          préfixe d'export du jeu déclaré dans explorer/datasets/<id>/dataset.json
          (window.AS485 pour l'AS-485), comme les autres fichiers de data/.

Convention (celle du classeur Stats.xlsx) : l'exercice N-(N+1) prend la population au 1er juillet N+1.
Régions sociosanitaires : identiques aux régions administratives, sauf la RSS 04 (Mauricie et Centre-du-Québec)
= régions administratives 04 + 17.

Les usagers viennent des fichiers déjà exportés par build_site.py ; seule la population, qui ne vient pas de
l'AS-485, est ajoutée ici.

Usage :
    python3 explorer/build_demographie.py [id]   # id du jeu déclaré (as485 par défaut)
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASETS = ROOT / "explorer" / "datasets"
SRC = ROOT / "explorer" / "demographie" / "population_isq.csv"
OUT = ROOT / "explorer" / "site" / "data" / "population.js"
RSS = {"17": "4"}  # région administrative -> région sociosanitaire, quand elles diffèrent
SOURCE = ("Institut de la statistique du Québec, Estimations de la population des régions administratives, "
          "1er juillet 1986 à 2025 (14 janvier 2026), d'après Statistique Canada")


def main():
    ds_id = sys.argv[1] if len(sys.argv) > 1 else "as485"
    ns = json.loads((DATASETS / ds_id / "dataset.json").read_text(encoding="utf-8"))["prefixe_export"]
    pop = defaultdict(lambda: defaultdict(int))  # code ('0' = Québec, sinon RSS) -> annee -> population
    statut = {}
    with SRC.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            code = str(int(r["code_region_admin"]))
            pop[RSS.get(code, code)][int(r["annee_1er_juillet"])] += int(r["population"])
            if r["statut"]:
                statut[int(r["annee_1er_juillet"])] = r["statut"]
    exercices = {f"{a - 1}-{a}": a for a in sorted(pop["0"])}
    data = {
        "source": SOURCE,
        "convention": "exercice N-(N+1) : population au 1er juillet N+1",
        "annee": exercices,
        "statut": {ex: statut[a] for ex, a in exercices.items() if a in statut},
        "quebec": {ex: pop["0"][a] for ex, a in exercices.items()},
        "regions": {code: {ex: v[a] for ex, a in exercices.items()} for code, v in sorted(pop.items()) if code != "0"},
    }
    OUT.write_text(f"window.{ns} = window.{ns} || {{}};\n{ns}[\"population\"] = " +
                   json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"{len(exercices)} exercices, {len(data['regions'])} régions écrits dans {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
