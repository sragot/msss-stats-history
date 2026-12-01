#!/usr/bin/env python3
"""Construit explorer/as485.sqlite à partir des fichiers sources du dossier AS485/.

Les fichiers sources (CSV, ZIP, Stats.xlsx) sont lus en lecture seule :
rien n'est modifié ni extrait sur le disque.

Usage :
    python3 explorer/build_db.py            # depuis la racine du dépôt
    python3 explorer/build_db.py --out autre.sqlite
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sqlite3
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "AS485"
STATS_XLSX = SRC / "Stats.xlsx"

YEAR_RE = re.compile(r"^(\d{4})-(\d{4})$")

SCHEMA = """
CREATE TABLE annees (
    annee        TEXT PRIMARY KEY,      -- '2010-2011'
    fichier      TEXT NOT NULL,         -- chemin source (zip!membre si zippé)
    format       TEXT NOT NULL,         -- 'ancien' (;) ou 'nouveau' (,)
    nb_lignes    INTEGER NOT NULL
);
CREATE TABLE regions (
    rss          INTEGER PRIMARY KEY,
    nom          TEXT NOT NULL
);
CREATE TABLE etablissements (
    no_etab      TEXT PRIMARY KEY,      -- code à 8 chiffres
    nom          TEXT NOT NULL,         -- nom de référence (Tech data, sinon CSV le plus récent)
    rss          INTEGER,
    type         TEXT NOT NULL,         -- 'CISSS/CIUSSS', 'CRDITED/CR', 'Privé/Autre'
    successeur   TEXT,                  -- no_etab du CISSS/CIUSSS qui l'a remplacé (NULL = lui-même ou Montréal)
    lien_note    TEXT,                  -- comment le lien a été établi
    premiere_annee TEXT,
    derniere_annee TEXT
);
CREATE TABLE noms_etablissements (      -- tous les libellés vus dans les CSV
    no_etab      TEXT NOT NULL,
    annee        TEXT NOT NULL,
    nom          TEXT NOT NULL,
    PRIMARY KEY (no_etab, annee)
);
CREATE TABLE installations (
    no_installation TEXT NOT NULL,
    no_etab      TEXT NOT NULL,
    annee        TEXT NOT NULL,
    nom          TEXT,
    PRIMARY KEY (no_installation, no_etab, annee)
);
CREATE TABLE valeurs (
    annee        TEXT NOT NULL,
    no_etab      TEXT NOT NULL,
    no_installation TEXT NOT NULL DEFAULT '',
    page         TEXT NOT NULL,         -- tel que publié, sans zéro de tête : '4', '4A', '13'
    sous_page    TEXT NOT NULL DEFAULT '',
    page_code    TEXT NOT NULL,         -- clé de gabarit : '4', '4-1', '13-2', '4A'
    ligne        INTEGER NOT NULL,
    colonne      INTEGER NOT NULL,
    valeur       REAL,
    valeur_saisie TEXT,
    rang         INTEGER NOT NULL DEFAULT 1  -- >1 quand la même cellule revient (doublons 2023-2024)
);
CREATE INDEX idx_valeurs_cellule ON valeurs (annee, page_code, ligne, colonne);
CREATE INDEX idx_valeurs_etab ON valeurs (annee, no_etab);

-- Une valeur par cellule et par établissement. Une cellule présente plusieurs fois
-- (installations ou doublons) est additionnée, sauf quand ces doublons sont ambigus :
-- alors valeur = NULL et ambigu = 1 (voir le rapport de contrôle).
-- Les pages reprises des PDF (table corrections) remplacent celles du CSV pour l'établissement.
CREATE TABLE corrections (
    annee        TEXT NOT NULL,
    no_etab      TEXT NOT NULL,
    page_code    TEXT NOT NULL,
    ligne        INTEGER NOT NULL,
    colonne      INTEGER NOT NULL,
    valeur       REAL,
    source       TEXT NOT NULL,         -- PDF d'où vient la valeur
    PRIMARY KEY (annee, no_etab, page_code, ligne, colonne)
);

-- Corrections ponctuelles de valeurs publiées (voir corrections/valeurs.csv).
CREATE TABLE corrections_cellules (
    annee        TEXT NOT NULL,
    no_etab      TEXT NOT NULL,
    page_code    TEXT NOT NULL,
    ligne        INTEGER NOT NULL,
    colonne      INTEGER NOT NULL,
    valeur       REAL NOT NULL,
    valeur_publiee REAL,
    note         TEXT NOT NULL,
    PRIMARY KEY (annee, no_etab, page_code, ligne, colonne)
);

CREATE VIEW cellules AS
SELECT b.annee, b.no_etab, b.page_code, b.ligne, b.colonne,
       COALESCE(k.valeur, b.valeur) AS valeur, b.ambigu, b.nb_lignes_source,
       CASE WHEN k.valeur IS NULL THEN b.source ELSE 'correction' END AS source,
       k.note AS note
FROM cellules_brutes b
LEFT JOIN corrections_cellules k USING (annee, no_etab, page_code, ligne, colonne);

CREATE VIEW cellules_brutes AS
SELECT annee, no_etab, page_code, ligne, colonne,
       CASE WHEN MAX(rang) > 1 THEN NULL ELSE SUM(valeur) END AS valeur,
       MAX(rang) > 1 AS ambigu,
       COUNT(*) AS nb_lignes_source,
       'csv' AS source
FROM valeurs v
WHERE NOT EXISTS (SELECT 1 FROM corrections c
                  WHERE c.annee = v.annee AND c.no_etab = v.no_etab AND c.page_code = v.page_code)
GROUP BY annee, no_etab, page_code, ligne, colonne
UNION ALL
SELECT annee, no_etab, page_code, ligne, colonne, valeur, 0, 1, 'pdf' FROM corrections;

-- Totaux par région (RSS) et pour tout le Québec.
CREATE VIEW cellules_region AS
SELECT c.annee, e.rss, c.page_code, c.ligne, c.colonne, SUM(c.valeur) AS valeur
FROM cellules c JOIN etablissements e USING (no_etab)
GROUP BY c.annee, e.rss, c.page_code, c.ligne, c.colonne;

CREATE VIEW cellules_quebec AS
SELECT annee, page_code, ligne, colonne, SUM(valeur) AS valeur
FROM cellules GROUP BY annee, page_code, ligne, colonne;
"""


# --------------------------------------------------------------------------- lecture des sources

def decode(raw: bytes) -> str:
    """Les fichiers sont surtout en Windows-1252 (tiret « – » = 0x96), quelques-uns en UTF-8."""
    for enc in ("utf-8", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("latin-1")


def repair(s: str) -> str:
    """Certains noms ont été encodés deux fois dans la source (« QuÃ©bec ») : on les répare."""
    if "Ã" in s or "Â" in s:
        try:
            return s.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return s


def find_source(year_dir: Path) -> tuple[str, str]:
    """Retourne (étiquette du fichier, texte décodé) de la BD de l'année."""
    csvs = sorted(year_dir.glob("*.csv"))
    zips = sorted(year_dir.glob("*.zip"))
    if csvs:
        if len(csvs) > 1:
            raise SystemExit(f"Plusieurs CSV dans {year_dir}: {csvs}")
        return csvs[0].relative_to(ROOT).as_posix(), decode(csvs[0].read_bytes())
    if zips:
        with zipfile.ZipFile(zips[0]) as z:
            members = [m for m in z.namelist() if m.lower().endswith(".csv")]
            if len(members) != 1:
                raise SystemExit(f"ZIP inattendu {zips[0]}: {members}")
            data = decode(z.read(members[0]))
        return f"{zips[0].relative_to(ROOT).as_posix()}!{members[0]}", data
    raise SystemExit(f"Aucune BD trouvée dans {year_dir}")


def strip_zeros(s: str) -> str:
    s = (s or "").strip()
    m = re.match(r"^0*(\d+)(.*)$", s)
    return (m.group(1) + m.group(2)) if m else s


def page_parts(raw_page: str, raw_sous: str | None) -> tuple[str, str]:
    """Normalise la page : '04-1' -> ('4','1'), '04A' -> ('4A',''), '9','' -> ('9','')."""
    raw_page = (raw_page or "").strip()
    sous = (raw_sous or "").strip()
    if "-" in raw_page:
        raw_page, sous = raw_page.split("-", 1)
    page = strip_zeros(raw_page)
    sous = strip_zeros(sous) if sous else ""
    return page, sous


def page_code(page: str, sous: str) -> str:
    return f"{page}-{sous}" if sous not in ("", "0") else page


def to_float(s: str):
    s = (s or "").strip().replace(",", ".")
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def read_year(annee: str, text: str):
    first = text[:300]
    delim = ";" if first.count(";") > first.count(",") else ","
    fmt = "ancien" if delim == ";" else "nouveau"
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delim)
    rows = []
    for r in reader:
        if fmt == "ancien":
            no_etab = r["CorrespEtabInstal"].strip()
            nom = repair(r["NomAbreg"].strip())
            page, sous = page_parts(r["P"], None)
            ligne, col = r["L"], r["C"]
            inst, inst_nom = "", ""
            per = r["PeriodeFinanciere"].strip()
            if per != annee:
                raise SystemExit(f"{annee}: PeriodeFinanciere inattendue {per!r}")
        else:
            no_etab = r["NoEtablissement"].strip()
            nom = repair(r["NomEtablissement"].strip())
            page, sous = page_parts(r["Page"], r["SousPage"])
            ligne, col = r["Ligne"], r["Colonne"]
            inst = (r.get("NoInstallation") or "").strip()
            inst_nom = repair((r.get("NomInstallation") or "").strip())
            deb = r["DateDebutAnneeFinanciere"][:4]
            if deb != annee[:4]:
                raise SystemExit(f"{annee}: DateDebutAnneeFinanciere inattendue {deb!r}")
        rows.append(dict(
            no_etab=no_etab, nom=nom, rss=int(r["RSS"]), page=page, sous=sous,
            ligne=int(ligne), colonne=int(col), saisie=r["ValeurSaisie"],
            valeur=to_float(r["Chiffre"]) if (r.get("Chiffre") or "").strip() else to_float(r["ValeurSaisie"]),
            inst=inst, inst_nom=inst_nom,
        ))
    return fmt, rows


# --------------------------------------------------------------------------- Stats.xlsx (Tech data)

def read_tech_data():
    """Lit la table des établissements et des régions de Stats.xlsx (lecture seule)."""
    try:
        import openpyxl
    except ImportError:
        print("openpyxl absent : la table Tech data est ignorée.", file=sys.stderr)
        return {}, {}
    if not STATS_XLSX.exists():
        print(f"{STATS_XLSX} absent : la table Tech data est ignorée.", file=sys.stderr)
        return {}, {}
    wb = openpyxl.load_workbook(STATS_XLSX, read_only=True, data_only=False)
    ws = wb["Tech data"]
    etabs, regions = {}, {}
    rows = list(ws.iter_rows(min_row=79, max_row=145, max_col=16, values_only=True))
    for row in rows:
        name, rss, region, uid = row[0], row[1], row[2], row[3]
        if not name:
            continue
        if isinstance(uid, (int, float)) and isinstance(rss, (int, float)) and str(int(uid)) not in etabs:
            etabs[str(int(uid))] = dict(nom=str(name).strip(), rss=int(rss), region=str(region).strip())
        if isinstance(rss, (int, float)) and region:
            regions[int(rss)] = str(region).strip()
        if isinstance(rss, (int, float)) and region is None and name and not uid:
            regions[int(rss)] = str(name).strip()   # tableau REGIONS (A130:B144)
    wb.close()
    return etabs, regions


# --------------------------------------------------------------------------- construction

def classify(no_etab: str, nom: str) -> str:
    n = nom.upper()
    if n.startswith("CISSS") or n.startswith("CIUSSS"):
        return "CISSS/CIUSSS"
    return "Autre établissement"


def build(out: Path) -> dict:
    years = sorted(d.name for d in SRC.iterdir() if d.is_dir() and YEAR_RE.match(d.name))
    tech_etabs, tech_regions = read_tech_data()

    if out.exists():
        out.unlink()
    con = sqlite3.connect(out)
    con.executescript(SCHEMA)

    stats = {}
    stats_corr = {}
    seen_names = defaultdict(dict)       # no_etab -> {annee: nom}
    etab_rss = {}
    etab_years = defaultdict(set)

    for annee in years:
        label, text = find_source(SRC / annee)
        fmt, rows = read_year(annee, text)
        con.execute("INSERT INTO annees VALUES (?,?,?,?)", (annee, label, fmt, len(rows)))

        rang = Counter()
        batch = []
        insts = {}
        for r in rows:
            key = (r["no_etab"], r["inst"], r["page"], r["sous"], r["ligne"], r["colonne"])
            rang[key] += 1
            batch.append((annee, r["no_etab"], r["inst"], r["page"], r["sous"],
                          page_code(r["page"], r["sous"]), r["ligne"], r["colonne"],
                          r["valeur"], r["saisie"], rang[key]))
            seen_names[r["no_etab"]][annee] = r["nom"]
            etab_rss[r["no_etab"]] = r["rss"]
            etab_years[r["no_etab"]].add(annee)
            if r["inst"]:
                insts[(r["inst"], r["no_etab"])] = r["inst_nom"]
        con.executemany("INSERT INTO valeurs VALUES (?,?,?,?,?,?,?,?,?,?,?)", batch)
        con.executemany("INSERT INTO installations VALUES (?,?,?,?)",
                        [(i, e, annee, n) for (i, e), n in insts.items()])

        dups = sum(1 for v in rang.values() if v > 1)
        dup_pages = sorted({page_code(k[2], k[3]) for k, v in rang.items() if v > 1}, key=page_sort_key)
        stats[annee] = dict(
            fichier=label, format=fmt, lignes=len(rows),
            etabs=len({r["no_etab"] for r in rows}),
            cellules=len(rang), cellules_en_double=dups, pages_doublons=dup_pages,
            zeros=sum(1 for r in rows if r["valeur"] == 0),
            non_numeriques=sum(1 for r in rows if r["valeur"] is None),
            avec_installation=sum(1 for r in rows if r["inst"]),
            pages=sorted({page_code(r["page"], r["sous"]) for r in rows}, key=page_sort_key),
        )

    # régions
    for rss, nom in sorted(tech_regions.items()):
        con.execute("INSERT INTO regions VALUES (?,?)", (rss, nom))

    # établissements + lien vers le successeur post-réforme
    last_year = years[-1]
    current = {e for e, ys in etab_years.items() if last_year in ys}
    cisss_by_rss = defaultdict(list)
    for e in current:
        cisss_by_rss[etab_rss[e]].append(e)

    for e in sorted(seen_names):
        names = seen_names[e]
        latest = names[max(names)]
        nom = tech_etabs.get(e, {}).get("nom", latest)
        rss = etab_rss[e]
        typ = classify(e, nom)
        if typ != "CISSS/CIUSSS" and e not in current:
            typ = "Avant la réforme"
        succ, note = None, None
        if e in current:
            note = "toujours actif"
        else:
            cands = [c for c in cisss_by_rss.get(rss, [])
                     if classify(c, seen_names[c][max(seen_names[c])]) == "CISSS/CIUSSS"]
            if len(cands) == 1:
                succ, note = cands[0], "par région (un seul CISSS/CIUSSS déclarant dans la RSS)"
            elif rss == 11:
                # Gaspésie–Îles : les Îles gardent leur numéro, le reste va au CISSS de la Gaspésie.
                gasp = [c for c in cands if "GASP" in seen_names[c][max(seen_names[c])].upper()]
                if gasp:
                    succ, note = gasp[0], "par région (Gaspésie ; les Îles gardent leur propre numéro)"
            elif len(cands) > 1:
                note = f"région partagée entre {len(cands)} CISSS/CIUSSS : comparaison régionale seulement"
            else:
                note = "aucun CISSS/CIUSSS déclarant dans la région"
        ys = sorted(etab_years[e])
        con.execute("INSERT INTO etablissements VALUES (?,?,?,?,?,?,?,?)",
                    (e, nom, rss, typ, succ, note, ys[0], ys[-1]))
        con.executemany("INSERT INTO noms_etablissements VALUES (?,?,?)",
                        [(e, a, n) for a, n in sorted(names.items())])

    # corrections ponctuelles de valeurs
    fv = ROOT / "explorer" / "corrections" / "valeurs.csv"
    if fv.exists():
        with open(fv, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter=";"))
        con.executemany("INSERT INTO corrections_cellules VALUES (?,?,?,?,?,?,?,?)",
                        [(r["exercice"], r["no_etab"], r["page"], int(r["ligne"]), int(r["colonne"]),
                          float(r["valeur"]), float(r["valeur_publiee"]) if r["valeur_publiee"] else None,
                          r["note"]) for r in rows])
        stats_corr[fv.name] = len(rows)
    # pages reprises des PDF (voir recuperer_2014_2015.py et recuperer_2023_2024.py)
    for f in sorted((ROOT / "explorer" / "corrections").glob("*_pdf.csv")):
        with open(f, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter=";"))
        con.executemany("INSERT INTO corrections VALUES (?,?,?,?,?,?,?)",
                        [(r["exercice"], r["no_etab"], r["page"], int(r["ligne"]), int(r["colonne"]),
                          float(r["valeur"]), r["pdf"]) for r in rows])
        stats_corr[f.name] = len(rows)
    con.commit()
    stats["_etabs"] = [dict(zip(("no_etab", "nom", "rss", "type", "successeur", "lien_note",
                                  "premiere_annee", "derniere_annee"), row))
                       for row in con.execute("SELECT * FROM etablissements ORDER BY rss, no_etab")]
    stats["_tech_absents"] = sorted(set(tech_etabs) - set(seen_names))
    stats["_csv_absents_tech"] = sorted(set(seen_names) - set(tech_etabs))
    stats["_succ_names"] = {e: seen_names[e][max(seen_names[e])] for e in seen_names}
    stats["_regions"] = tech_regions
    con.close()
    return stats


def page_sort_key(code: str):
    m = re.match(r"^(\d+)([A-Z]?)(?:-(\d+))?$", code)
    if not m:
        return (999, code, 0)
    return (int(m.group(1)), m.group(2), int(m.group(3) or 0))


# --------------------------------------------------------------------------- rapport

def n(x: int) -> str:
    return f"{x:,}".replace(",", "\u202f")


def write_report(stats: dict, path: Path, db_name: str):
    years = [k for k in stats if not k.startswith("_")]
    L = []
    L.append("# Rapport de contrôle : base AS-485\n")
    L.append(f"Produit par `explorer/build_db.py` (base : `{db_name}`). Ne pas modifier à la main : "
             "relancer le script.\n")
    L.append("## Par exercice\n")
    L.append("| Exercice | Format | Lignes | Établ. | Cellules distinctes | Cellules en double | Zéros | "
             "Lignes avec installation | Pages |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for a in years:
        s = stats[a]
        L.append(f"| {a} | {s['format']} | {n(s['lignes'])} | {s['etabs']} | {n(s['cellules'])} | "
                 f"{n(s['cellules_en_double'])} | {n(s['zeros'])} | {n(s['avec_installation'])} | "
                 f"{len(s['pages'])} |")
    L.append("")
    L.append("Lecture : *Cellules en double* = même établissement, installation, page, ligne et colonne "
             "plus d'une fois dans le fichier. Elles sont gardées toutes dans `valeurs` (colonne `rang`), "
             "mais la vue `cellules` les marque `ambigu = 1` avec une valeur vide.\n")

    L.append("## Anomalies repérées\n")
    for a in years:
        s = stats[a]
        notes = []
        if s["cellules_en_double"]:
            pg = ", ".join(s["pages_doublons"])
            notes.append(f"{n(s['cellules_en_double'])} cellules en double (pages {pg}), sans numéro "
                         "d'installation pour les distinguer")
        if s["zeros"] == 0:
            notes.append("aucune valeur à 0 : les zéros ne sont pas publiés, une cellule absente vaut 0")
        if s["non_numeriques"]:
            notes.append(f"{s['non_numeriques']} valeurs non numériques")
        if notes:
            L.append(f"- **{a}** : " + " ; ".join(notes) + ".")
    L.append("")
    L.append("En 2011-2012 et 2012-2013, les doublons sont sur la page 1 (liste des installations : "
             "plusieurs installations sur la même ligne).\n")
    L.append("En 2023-2024, le CSV publié a perdu les numéros de ligne de certaines sections. Exemple, "
             "CISSS du Bas-Saint-Laurent, page 9, colonne 1 : le CSV donne trois valeurs pour la ligne 1 "
             "(78, 85, 153), alors que le PDF rempli les place aux lignes 11 (TSA), 4 (DI) et 1 (DITSA). "
             "En fait, chaque ligne d'un groupe reçoit les valeurs de toutes les lignes du groupe, et les "
             "pages 14 et 15 sont croisées entre elles. Ces pages (9, 11, 13, 13-1, 13-2, 14, 15) sont "
             "reprises des PDF remplis par `recuperer_2023_2024.py` (fichier `corrections/2023-2024_pdf.csv`, "
             "table `corrections`) : pour chaque établissement et colonne, les valeurs lues dans le PDF sont "
             "exactement celles du CSV, seule leur ligne change.\n")
    L.append("En 2014-2015, le CSV publié ne contient que les sommaires 5T, 6T et 13T ; les pages de détail "
             "5A, 5B, 6A, 6B, 13A et 13B (DI et TSA) sont reprises des PDF remplis par "
             "`recuperer_2014_2015.py` (fichier `corrections/2014-2015_pdf.csv`). Pour chaque établissement, "
             "ligne et colonne, A + B égale le sommaire publié.\n")

    L.append("## Pages présentes par exercice\n")
    L.append("| Exercice | Pages |")
    L.append("|---|---|")
    for a in years:
        L.append(f"| {a} | {', '.join(stats[a]['pages'])} |")
    L.append("")

    L.append("## Établissements et lien vers les CISSS/CIUSSS\n")
    L.append("Noms de référence tirés de l'onglet Tech data de `AS485/Stats.xlsx` quand le numéro y figure. "
             "Le successeur est établi par région (RSS). Montréal (RSS 6) est partagée entre trois CIUSSS : "
             "on y compare au niveau régional, comme dans Stats.xlsx (« All Of Montreal »).\n")
    L.append("| RSS | No | Nom | Type | Années | Successeur | Lien |")
    L.append("|---:|---|---|---|---|---|---|")
    names = stats["_succ_names"]
    for e in stats["_etabs"]:
        succ = f"{e['successeur']} ({names.get(e['successeur'], '')})" if e["successeur"] else ""
        L.append(f"| {e['rss']} | {e['no_etab']} | {e['nom']} | {e['type']} | "
                 f"{e['premiere_annee']} → {e['derniere_annee']} | {succ} | {e['lien_note'] or ''} |")
    L.append("")
    if stats["_tech_absents"]:
        L.append("Numéros de Tech data absents des CSV : " + ", ".join(stats["_tech_absents"]) + ".\n")
    if stats["_csv_absents_tech"]:
        L.append("Numéros des CSV absents de Tech data : " + ", ".join(stats["_csv_absents_tech"]) + ".\n")
    path.write_text("\n".join(L), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "explorer" / "as485.sqlite"))
    ap.add_argument("--report", default=str(ROOT / "explorer" / "rapport_controle.md"))
    args = ap.parse_args()
    out = Path(args.out)
    stats = build(out)
    write_report(stats, Path(args.report), out.name)
    n = sum(stats[a]["lignes"] for a in stats if not a.startswith("_"))
    print(f"{out} : {n:,} lignes, {len(stats['_etabs'])} établissements. Rapport : {args.report}")


if __name__ == "__main__":
    main()
