#!/usr/bin/env python3
"""Exporte les observations des Contours financiers pour la page « tableau » du site (contours.html).

Lit explorer/datasets/contours/observations.csv (produit par explorer/build_contours.py, qui lit
les xlsx sans les modifier) et explorer/datasets/contours/dataset.json, puis écrit
explorer/site/data/contours.js : window.CONTOURS = { meta, obs, tot }.

Le fichier est un .js (et non un .json) pour que la page fonctionne aussi ouverte directement
depuis le disque (file://), sans serveur ni fetch.

Aucune donnée n'est modifiée ni inventée : chaque valeur est recopiée telle quelle. Clé d'une
observation : "exercice|vue|programme|mesure|rss" (aucun libellé ne contient « | »). Une cellule
en doublon (mêmes exercice/vue/programme/mesure/rss avec plusieurs source_cellule — ex. RSS 09 en
2024-2025) a pour valeur la liste de ses valeurs, jamais une somme. « tot » liste les clés dont
est_total_fichier = « oui » (le total Québec du fichier, rss vide).

Sortie :
    explorer/site/data/contours.js    window.CONTOURS (métadonnées + observations compactes)

Usage :
    python3 explorer/build_contours.py        # si observations.csv n'existe pas encore
    python3 explorer/build_contours_site.py
    python3 explorer/build_accueil.py         # menu du site (entrée « Dépenses par programmes »)
"""

from __future__ import annotations

import csv
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "explorer" / "datasets" / "contours"
SITE = ROOT / "explorer" / "site"

# Libellés des deux vues du jeu « tableau » (texte d'interface, en français)
VUES = {
    "D": {"titre": "Dépenses par programme × région (vue D)"},
    "B": {"titre": "Services à domicile par programme × région (vue B)"},
}

def commit_court() -> str:
    """Version git courte, comme dans build_site.py (champ meta.commit)."""
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def main() -> None:
    ds = json.loads((DATASET / "dataset.json").read_text(encoding="utf-8"))

    obs: dict[str, float | list[float]] = {}
    tot: dict[str, int] = {}
    exercices: set[str] = set()
    territoires: dict[str, str] = {}
    nb_doublons = 0

    with (DATASET / "observations.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            cle = "|".join((row["exercice"], row["vue"], row["programme"], row["mesure"], row["rss"]))
            valeur = float(row["valeur"])
            if cle in obs:  # cellule en doublon : on garde la liste des valeurs, sans les additionner
                v = obs[cle]
                if isinstance(v, list):
                    v.append(valeur)
                else:
                    obs[cle] = [v, valeur]
                nb_doublons += 1
            else:
                obs[cle] = valeur
            if row["est_total_fichier"] == "oui":
                tot[cle] = 1
            exercices.add(row["exercice"])
            territoires.setdefault(row["rss"], row["territoire"])

    # la première vue déclarée (liste de pages, comme as485) donne le titre de la page
    vues_pages = ds.get("vues") if isinstance(ds.get("vues"), list) else []
    premiere_vue = vues_pages[0] if vues_pages else {}
    meta = {
        "id": ds["id"],
        "titre": ds["titre"],
        "nom": ds.get("nom_explorateur", ds["titre"]),
        "titre_page": premiere_vue.get("titre", ds["titre"]),
        "sous_titre": premiere_vue.get("sous_titre", ""),
        "source": ds.get("source", ""),
        "dossier_source": ds.get("dossier_source", ""),
        "licence_donnees": ds.get("licence_donnees", ""),
        "licence_code": ds.get("licence_code", ""),
        "unite": (ds.get("mesures") or [{}])[0].get("unite", "$"),
        "monnaie": (ds.get("mesures") or [{}])[0].get("monnaie", "courant"),
        "vues": VUES,
        "formes_par_periode": ds.get("formes_par_periode", []),
        "ruptures": ds.get("ruptures", []),
        "exercices": sorted(exercices),
        # territoires : Québec (total du fichier, rss vide) d'abord, puis les RSS 01 à 18
        "territoires": ([{"rss": "", "nom": territoires.get("", "Québec")}]
                        + [{"rss": r, "nom": territoires[r]} for r in sorted(territoires) if r]),
        "commit": commit_court(),
    }

    data = {"meta": meta, "obs": obs, "tot": tot}
    sortie = SITE / "data" / "contours.js"
    sortie.write_text("window.CONTOURS = " +
                      json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                      encoding="utf-8")
    print(f"{len(obs)} observations ({nb_doublons} cellules en doublon), "
          f"{len(tot)} totaux du fichier, {sortie.stat().st_size / 1e3:.0f} ko dans {sortie} "
          f"(commit {meta['commit'] or 'inconnu'})")


if __name__ == "__main__":
    main()
