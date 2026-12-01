#!/usr/bin/env python3
"""Exporte la base et les gabarits d'un jeu de données pour le visualiseur web (explorer/site/).

Le jeu est déclaré dans explorer/datasets/<id>/dataset.json (id, titres, nom du formulaire,
préfixe des exports, source, licences, vues). Le script en déduit le registre global
window.SITE (jeux déclarés et jeu courant), exporté dans data/site.js : les pages du
visualiseur y lisent leurs valeurs (nom du formulaire, préfixe des exports, libellés)
au lieu de constantes en dur.

Les données sont écrites en fichiers .js (et non .json) pour que la page fonctionne aussi
ouverte directement depuis le disque (file://), sans serveur. Le namespace global des
données est le préfixe d'export du jeu (window.AS485 pour l'AS-485).

Sorties :
    explorer/site/data/site.js           registre window.SITE (jeux déclarés, jeu courant)
    explorer/site/data/meta.js           id du jeu, exercices, familles, régions, établissements
    explorer/site/data/<exercice>.js     cellules par établissement
    explorer/site/data/gabarits/<famille>.js
    explorer/site/data/series.js         cellule -> série (equivalences/series.json) et thèmes

Usage :
    python3 explorer/build_db.py        # si la base n'existe pas encore
    python3 explorer/build_gabarits.py  # si les gabarits ont changé
    python3 explorer/build_equivalences.py  # si les gabarits ou les équivalences ont changé
    python3 explorer/build_site.py [id]   # id du jeu déclaré (as485 par défaut)
"""
from __future__ import annotations

import json
import re
import sqlite3
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from unites import unites_gabarit

NON_COMPTE = re.compile(r"jours|délai|delai|moyen|médian|median", re.I)


def poids_gabarit(g):
    """Pondération des moyennes et médianes pour les sommes régionales et québécoises.

    {page: {ligne: [ligne_poids, colonne_poids ou None]}} : une ligne « Délai moyen/médian » est pondérée
    par la ligne « Nombre de … » qui la précède dans le bloc (même colonne) ; la « Durée moyenne de séjour »
    par le total des départs et décès classés selon la durée de séjour (colonne Total)."""
    out = {}
    for code, p in g["pages"].items():
        d = {}
        classement = None
        for b in p["blocs"]:
            if "durée de séjour" in (b.get("titre") or "").lower():
                tot = [int(c) for c, v in b["colonnes"].items() if (v or "").lower().startswith("total")]
                fin = [int(l) for l, i in b["lignes"].items() if (i.get("libelle") or "").lower().startswith("total")]
                if tot and fin:
                    classement = [fin[-1], tot[0]]
        for b in p["blocs"]:
            compte = None
            for ln, info in sorted(b["lignes"].items(), key=lambda kv: int(kv[0])):
                lab = (info.get("libelle") or "").lower()
                if "nombre" in lab and not NON_COMPTE.search(lab):
                    compte = int(ln)
                elif "durée moyenne de séjour" in lab and classement:
                    d[ln] = classement
                elif re.search(r"moyen|médian|median", lab) and compte:
                    d[ln] = [compte, None]
        if d:
            out[code] = d
    return out

ROOT = Path(__file__).resolve().parent.parent
DATASETS = ROOT / "explorer" / "datasets"
GAB = ROOT / "explorer" / "gabarits"
SITE = ROOT / "explorer" / "site"


def charger_dataset(ds_id: str) -> dict:
    """Lit la déclaration d'un jeu : explorer/datasets/<id>/dataset.json."""
    return json.loads((DATASETS / ds_id / "dataset.json").read_text(encoding="utf-8"))


def charger_datasets() -> dict:
    """Tous les jeux déclarés, indexés par id (registre window.SITE)."""
    out = {}
    for f in sorted(DATASETS.glob("*/dataset.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("type", "formulaire") != "formulaire":  # ex. « tableau » : pas de pages du visualiseur
            continue
        out[d["id"]] = d
    return out


def js(var: str, obj, ns: str) -> str:
    return f"window.{ns} = window.{ns} || {{}};\n{ns}[{json.dumps(var)}] = " + \
        json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ";\n"


def num(v):
    if v is None:
        return None
    return int(v) if float(v).is_integer() else round(v, 4)


def main():
    ds_id = sys.argv[1] if len(sys.argv) > 1 else "as485"
    ds = charger_dataset(ds_id)
    ns = ds["prefixe_export"]  # namespace global des données (window.AS485 pour l'AS-485)
    db = ROOT / "explorer" / ds["db"]
    con = sqlite3.connect(db)
    data = SITE / "data"
    (data / "gabarits").mkdir(parents=True, exist_ok=True)

    # registre global des jeux de données, lu par les pages du visualiseur
    site = {"courant": ds_id, "datasets": charger_datasets()}
    (data / "site.js").write_text("window.SITE = " +
                                  json.dumps(site, ensure_ascii=False, separators=(",", ":")) + ";\n",
                                  encoding="utf-8")

    familles = {}
    for f in sorted(GAB.glob("*.json")):
        g = json.loads(f.read_text(encoding="utf-8"))
        familles[g["famille"]] = {"annees": g["annees"], "note": g["note"], "source": g["source"]}
        g["unites"] = unites_gabarit(g)
        g["poids"] = poids_gabarit(g)
        (data / "gabarits" / f"{g['famille']}.js").write_text(js("gabarit:" + g["famille"], g, ns), encoding="utf-8")
    famille_de = {a: fam for fam, cfg in familles.items() for a in cfg["annees"]}

    annees = [a for (a,) in con.execute("SELECT annee FROM annees ORDER BY annee")]
    sources = {a: f for a, f in con.execute("SELECT annee, fichier FROM annees")}
    regions = {r: n for r, n in con.execute("SELECT rss, nom FROM regions ORDER BY rss")}
    etabs = {}
    for no, nom, rss, typ, succ, prem, der in con.execute(
            "SELECT no_etab, nom, rss, type, successeur, premiere_annee, derniere_annee FROM etablissements"):
        etabs[no] = {"nom": nom, "rss": rss, "type": typ, "successeur": succ, "premiere": prem, "derniere": der}
    noms = defaultdict(dict)
    for no, annee, nom in con.execute("SELECT no_etab, annee, nom FROM noms_etablissements"):
        noms[annee][no] = nom

    par_annee = {}
    for annee in annees:
        cells = defaultdict(lambda: defaultdict(dict))
        for no, page, ligne, col, val, amb in con.execute(
                "SELECT no_etab, page_code, ligne, colonne, valeur, ambigu FROM cellules WHERE annee=?", (annee,)):
            cells[no][page][f"{ligne}.{col}"] = None if amb else num(val)
        corr = defaultdict(dict)
        for no, page, ligne, col, pub, note in con.execute(
                "SELECT no_etab, page_code, ligne, colonne, valeur_publiee, note FROM corrections_cellules "
                "WHERE annee=?", (annee,)):
            corr[no][f"{page}:{ligne}.{col}"] = {"publiee": num(pub), "note": note}
        (data / f"{annee}.js").write_text(js("annee:" + annee, {"annee": annee, "cellules": cells,
                                                                "corrections": corr}, ns),
                                          encoding="utf-8")
        par_annee[annee] = {"famille": famille_de.get(annee), "source": sources[annee],
                            "etablissements": {no: noms[annee].get(no, etabs[no]["nom"]) for no in sorted(cells)},
                            "zeros_omis": annee == "2024-2025",
                            "pages_pdf": [p for (p,) in con.execute(
                                "SELECT DISTINCT page_code FROM corrections WHERE annee=?", (annee,))],
                            "pages_absentes_csv": [p for (p,) in con.execute(
                                "SELECT DISTINCT page_code FROM corrections WHERE annee=? AND page_code NOT IN "
                                "(SELECT page_code FROM valeurs WHERE annee=?)", (annee, annee))]}

    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                                text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        commit = ""
    meta = {"dataset": ds_id, "annees": par_annee, "familles": familles, "regions": regions,
            "etablissements": etabs, "commit": commit}
    (data / "meta.js").write_text(js("meta", meta, ns), encoding="utf-8")

    # séries (équivalences entre familles) : identifiants numérotés pour alléger le fichier
    series = json.loads((ROOT / "explorer" / "equivalences" / "series.json").read_text(encoding="utf-8"))
    ids, par_famille = {}, {}
    for fam, cells in series.items():
        par_famille[fam] = {k: ids.setdefault(sid, len(ids)) for k, sid in cells.items()}
    themes = json.loads((ROOT / "explorer" / "themes.json").read_text(encoding="utf-8"))
    (data / "series.js").write_text(js("series", {"ids": list(ids), "familles": par_famille,
                                                  "themes": themes}, ns), encoding="utf-8")
    total = sum(p.stat().st_size for p in data.rglob("*.js"))
    print(f"{len(annees)} exercices, {len(etabs)} établissements, {total / 1e6:.1f} Mo dans {data} "
          f"(jeu {ds_id}, registre window.SITE dans data/site.js)")


if __name__ == "__main__":
    main()
