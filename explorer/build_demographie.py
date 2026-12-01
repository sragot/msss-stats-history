#!/usr/bin/env python3
"""Exporte les données de population pour la page démographique du visualiseur (explorer/site/demographie.html).

Entrée  : explorer/demographie/population_quebec.csv (exercice;population;source)
Sortie  : explorer/site/data/population.js

Les usagers viennent des fichiers déjà exportés par build_site.py (page 23 à partir de 2013-2014,
pages 4A et 4B, ligne 08, avant) ; seule la population, qui ne vient pas de l'AS-485, est ajoutée ici.

Usage :
    python3 explorer/build_demographie.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "explorer" / "demographie" / "population_quebec.csv"
OUT = ROOT / "explorer" / "site" / "data" / "population.js"


def main():
    pop = {}
    with SRC.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            pop[r["exercice"]] = {"population": int(r["population"]), "source": r["source"]}
    OUT.write_text("window.AS485 = window.AS485 || {};\nAS485[\"population\"] = " +
                   json.dumps({"quebec": pop}, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    print(f"{len(pop)} exercices de population écrits dans {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
