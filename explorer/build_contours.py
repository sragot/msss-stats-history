#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ingeste les vues « dépenses par programme × région » (vue D) et « SAD par programme × région »
(vue B) des Contours financiers du MSSS, pour les 12 exercices 2013-2014 à 2024-2025.

Lecture seule des xlsx sources (openpyxl, data_only=True, read_only=False : valeurs en cache
des formules) : aucune source n'est modifiée ni copiée. Les vues par centre d'activités (A et C)
et les feuilles « Syntése », « Par CA_SQ_MSSS », « Info BD » de 2024-2025 ne sont pas couvertes :
elles sont listées comme « non couvertes » dans le rapport. Une feuille ou une forme non reconnue
est signalée, jamais devinée.

Sorties :
    explorer/datasets/contours/observations.csv   observations normalisées (UTF-8, « ; »)
    explorer/datasets/contours/rapport_controle.md  couverture, anomalies, totaux recalculés,
                                                    comparaison avec les xlsx de Samuel, non couvert

Usage :
    python3 explorer/build_contours.py

Licence : MIT (voir LICENSE à la racine du dépôt). Les données transformées sont sous
CC BY 4.0 (© Samuel Ragot, LICENCE-DONNEES.md).
"""

from __future__ import annotations

import csv
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
DOSSIER_CONTOURS = ROOT / "Contours financiers"
DOSSIER_SAMUEL = ROOT.parent / "msss-stats-history" / "_eval_generalisation"  # lecture seule, hors Git
DOSSIER_SORTIE = ROOT / "explorer" / "datasets" / "contours"

EXERCICES = [f"{a}-{b}" for a, b in zip(range(2013, 2025), range(2014, 2026))]

ENTETE_CSV = ["jeu", "exercice", "vue", "programme", "mesure", "territoire", "rss", "unite",
              "valeur", "source_fichier", "source_feuille", "source_cellule", "est_total_fichier"]

# Noms canoniques des programmes (clé = texte normalisé, valeur = libellé retenu).
PROGRAMMES = {
    "services generaux": "Services généraux",
    "sante physique": "Santé physique",
    "sante mentale": "Santé mentale",
    "sante publique": "Santé publique",
    "soutien a l'autonomie des pa": "Soutien à l'autonomie des PA",
    "deficience intellectuelle et tsa": "Déficience intellectuelle et TSA",
    "deficience physique": "Déficience physique",
    "dependances": "Dépendances",
    "jeunes en difficultes": "Jeunes en difficulté",
    "jeunes en difficulte": "Jeunes en difficulté",
    "administration": "Administration",
    "soutien aux services": "Soutien aux services",
    "gestion des batiments et des equipements": "Gestion des bâtiments et des équipements",
    "gestion des batiments": "Gestion des bâtiments et des équipements",
}

# Blocs-programmes de la vue B avant 2016-2017 (forme « blocs-lignes », en capitales).
BLOCS_B = {
    "services generaux": "Services généraux",
    "deficience physique": "Déficience physique",
    "deficience intellectuelle et tsa": "Déficience intellectuelle et TSA",
    "soutien a l'autonomie des pa": "Soutien à l'autonomie des PA",
    "sante mentale": "Santé mentale",
    "sante physique": "Santé physique",
    "sante publique": "Santé publique",
    "ensemble des clienteles": "Ensemble des clientèles",
}

# Régions sociosanitaires (clé = nom normalisé avec espaces ramenés à « - »).
RSS_NOMS = {
    "bas-saint-laurent": "Bas-Saint-Laurent",
    "saguenay-lac-saint-jean": "Saguenay-Lac-Saint-Jean",
    "capitale-nationale": "Capitale-Nationale",
    "mauricie-et-centre-du-quebec": "Mauricie et Centre-du-Québec",
    "estrie": "Estrie",
    "montreal": "Montréal",
    "outaouais": "Outaouais",
    "abitibi-temiscamingue": "Abitibi-Témiscamingue",
    "cote-nord": "Côte-Nord",
    "nord-du-quebec": "Nord-du-Québec",
    "gaspesie-iles-de-la-madeleine": "Gaspésie-Îles-de-la-Madeleine",
    "chaudiere-appalaches": "Chaudière-Appalaches",
    "laval": "Laval",
    "lanaudiere": "Lanaudière",
    "laurentides": "Laurentides",
    "monteregie": "Montérégie",
    "nunavik": "Nunavik",
    "terres-cries-de-la-baie-james": "Terres-Cries-de-la-Baie-James",
}

# Motifs (texte normalisé) des lignes d'en-tête, titres et notes de pied à ignorer.
MOTS_IGNORES = (
    "n. b.", "annee", "version", "document de travail", "excluant", "incluant", "source :",
    "dgcfib", "dgfib", "services a domicile", "les depenses par programme", "par region",
    "etablissements sous la gouverne", "description des sources",
    "composantes du contour", "tableau 1", "sad par", "depenses sad",
)

# Feuilles de 2024-2025 hors périmètre de cette passe (listées comme « non couvertes »).
FEUILLES_NON_COUVERTES = ("synt", "info bd", "par ca_sq_msss")


def normaliser(s) -> str:
    """Minuscules, accents supprimés, apostrophes et espaces normalisés (pour comparer)."""
    if s is None:
        return ""
    t = unicodedata.normalize("NFKD", str(s))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[’ʼ`´]", "'", t).lower().replace("*", " ")
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"-+", "-", t)
    return t.strip()


def cle_region(nom: str) -> str:
    """Clé de rapprochement d'un nom de région (espaces ramenés à « - »)."""
    return normaliser(nom).replace(" ", "-")


def parse_rss(c0: str):
    """Reconnaît « RSS 01  Bas-Saint-Laurent » → (« 01 », nom normalisé), sinon None."""
    m = re.match(r"^rss (\d{1,2})(?: (.*))?$", c0)
    if not m:
        return None
    return m.group(1).zfill(2), normaliser(m.group(2) or "")


def est_total_quebec(c0: str) -> bool:
    """Ligne de total Québec du fichier (« TOTAL QUÉBEC », « Ensemble Québec », « (CDN) »…)."""
    return c0 == "ensemble quebec" or c0.startswith("total quebec")


def classer_fichier(nom: str):
    """Classe un xlsx de l'exercice en vue « B » (SAD par programme × région) ou « D »."""
    n = normaliser(nom)
    if "prog" not in n or "region" not in n:
        return None
    if "sad" in n or "domicile" in n:
        return "B"
    return "D"


def feuille_non_couverte(titre: str) -> bool:
    t = normaliser(titre)
    return any(m in t for m in FEUILLES_NON_COUVERTES)


def lire_lignes(ws) -> list:
    """Valeurs de la feuille (data_only : cache des formules), ligne par ligne."""
    return [[c.value for c in row] for row in ws.iter_rows()]


def nb_programmes_entete(row) -> int:
    """Nombre de cellules d'en-tête (colonnes 2+) reconnues comme des programmes."""
    return sum(1 for c in row[1:] if normaliser(c) in PROGRAMMES)


def detecter_forme(lignes):
    """« blocs-lignes » (vue B avant 2016-2017), « matrice », ou None si non reconnue."""
    for row in lignes[:400]:
        if row and normaliser(row[0]) in BLOCS_B:
            return "blocs-lignes"
    for row in lignes:
        if nb_programmes_entete(row) >= 3:
            return "matrice"
    return None


def construire_colmap(row, anomalies, no_ligne) -> dict:
    """Colonnes de données d'une ligne d'en-tête matrice : {index: (programme, mesure)}."""
    colmap = {}
    for j, c in enumerate(row):
        if j == 0:
            continue
        h = normaliser(c)
        if not h or h == "%":
            if h == "%":
                anomalies.append(f"ligne {no_ligne}, colonne {get_column_letter(j + 1)} : "
                                 f"colonne « % » ignorée")
            continue
        if h in PROGRAMMES:
            colmap[j] = (PROGRAMMES[h], "depense")
        elif h == "grand total":
            colmap[j] = ("", "GRAND TOTAL")
        else:
            anomalies.append(f"ligne {no_ligne}, colonne {get_column_letter(j + 1)} : "
                             f"en-tête non reconnu « {c} » ignoré")
    return colmap


def classer_ligne(c0: str, row, colmap: dict) -> str:
    """Classe une ligne dont la colonne 1 n'est ni une RSS ni un total Québec."""
    if c0 == "pourcentage":
        return "pourcentage"
    if c0.startswith("total"):
        return "sous_total"
    if any(c0.startswith(m) for m in MOTS_IGNORES):
        return "ignore"
    if any(isinstance(row[j], (int, float)) for j in colmap if j < len(row)):
        return "non_reconnue"
    return "ignore"


def emettre(row, no_ligne, colmap, programme_courant, territoire, rss, est_total, vue, exercice,
            obs, anomalies, vides, negatifs):
    """Émet une observation par colonne de données reconnue ; compte vides et négatifs."""
    for j, (prog, mes) in colmap.items():
        prog = programme_courant if programme_courant is not None else prog
        v = row[j] if j < len(row) else None
        coord = f"{get_column_letter(j + 1)}{no_ligne}"
        if v is None or v == "":
            vides.append(f"{exercice}/{vue} {coord}")
            continue
        if not isinstance(v, (int, float)):
            anomalies.append(f"{exercice}/{vue} cellule {coord} : valeur non numérique {v!r} ignorée")
            continue
        if v < 0:
            negatifs.append(f"{exercice}/{vue} cellule {coord} : {v}")
        obs.append({"exercice": exercice, "vue": vue, "programme": prog, "mesure": mes,
                    "territoire": territoire, "rss": rss, "valeur": v,
                    "est_total": est_total, "cellule": coord})


def parser_matrice(lignes, vue, exercice):
    """Forme « matrice » : programmes en colonnes, RSS en lignes (vues B et D)."""
    obs, anomalies, vides, negatifs = [], [], [], []
    colmap = None
    for i, row in enumerate(lignes):
        no = i + 1
        if nb_programmes_entete(row) >= 3:  # ligne d'en-tête (répétée en 2024-2025)
            colmap = construire_colmap(row, anomalies, no)
            continue
        if colmap is None:
            continue
        c0 = normaliser(row[0] if row else None)
        if not c0:
            continue
        rss = parse_rss(c0)
        if rss:
            num, nom = rss
            cle = cle_region(nom)
            if cle in RSS_NOMS:
                territoire = RSS_NOMS[cle]
            else:
                territoire = nom or num
                anomalies.append(f"{exercice}/{vue} ligne {no} : région non reconnue « {row[0]} »")
            emettre(row, no, colmap, None, territoire, num, "non", vue, exercice,
                    obs, anomalies, vides, negatifs)
            continue
        if est_total_quebec(c0):
            emettre(row, no, colmap, None, "Québec", "", "oui", vue, exercice,
                    obs, anomalies, vides, negatifs)
            continue
        cat = classer_ligne(c0, row, colmap)
        if cat == "non_reconnue":
            anomalies.append(f"{exercice}/{vue} ligne {no} : ligne non reconnue « {row[0]} » ignorée")
        elif cat == "sous_total":
            anomalies.append(f"{exercice}/{vue} ligne {no} : sous-total « {row[0]} » non ingéré")
        elif cat == "pourcentage":
            anomalies.append(f"{exercice}/{vue} ligne {no} : ligne « Pourcentage » ignorée")
    return obs, anomalies, vides, negatifs


def parser_blocs(lignes, vue, exercice):
    """Forme « blocs-lignes » (vue B 2013-2014 à 2015-2016) : blocs par programme en lignes,
    5 mesures en colonnes (en-tête sur 3 lignes)."""
    obs, anomalies, vides, negatifs = [], [], [], []
    j0, mesures = None, []
    for i, row in enumerate(lignes[:30]):
        cells = [normaliser(c) for c in row[1:8]]
        if "sous" in cells:
            j0 = 1 + cells.index("sous")
            for j in range(j0, min(j0 + 5, len(row))):
                morceaux = [str(lignes[k][j]).strip() for k in (i, i + 1, i + 2)
                            if j < len(lignes[k]) and lignes[k][j] not in (None, "")]
                mesures.append(re.sub(r"\s+", " ", " ".join(morceaux)))
            break
    if not mesures:
        anomalies.append(f"{exercice}/{vue} : en-tête des mesures (SOUS-TOTAL…) non trouvé")
        return obs, anomalies, vides, negatifs
    colmap = {j0 + k: (None, mes) for k, mes in enumerate(mesures)}
    prog = None
    for i, row in enumerate(lignes):
        no = i + 1
        c0 = normaliser(row[0] if row else None)
        if not c0:
            continue
        if c0 in BLOCS_B:
            prog = BLOCS_B[c0]
            continue
        rss = parse_rss(c0)
        if rss and prog:
            num, nom = rss
            cle = cle_region(nom)
            territoire = RSS_NOMS.get(cle, nom or num)
            if cle not in RSS_NOMS:
                anomalies.append(f"{exercice}/{vue} ligne {no} : région non reconnue « {row[0]} »")
            emettre(row, no, colmap, prog, territoire, num, "non", vue, exercice,
                    obs, anomalies, vides, negatifs)
            continue
        if prog and c0 == "total":  # ligne « TOTAL » du bloc = total Québec du fichier
            emettre(row, no, colmap, prog, "Québec", "", "oui", vue, exercice,
                    obs, anomalies, vides, negatifs)
            continue
        cat = classer_ligne(c0, row, colmap)
        if cat == "non_reconnue":
            anomalies.append(f"{exercice}/{vue} ligne {no} : ligne non reconnue « {row[0]} » ignorée")
        elif cat == "sous_total":
            anomalies.append(f"{exercice}/{vue} ligne {no} : sous-total « {row[0]} » non ingéré")
    return obs, anomalies, vides, negatifs


def ingester_exercice(exercice, couverture, non_couvertes, toutes_obs, toutes_anomalies,
                      vides, negatifs, erreurs):
    """Ingère les vues B et D d'un exercice ; alimente les listes de contrôle."""
    dossier = DOSSIER_CONTOURS / exercice
    if not dossier.is_dir():
        erreurs.append(f"{exercice} : dossier absent {dossier.relative_to(ROOT).as_posix()}")
        return
    for vue in ("B", "D"):
        fichiers = [f for f in sorted(dossier.glob("*.xlsx")) if classer_fichier(f.name) == vue]
        if not fichiers:
            erreurs.append(f"{exercice} : aucun fichier reconnu pour la vue {vue}")
            continue
        if len(fichiers) > 1:
            erreurs.append(f"{exercice} : {len(fichiers)} fichiers candidats pour la vue {vue} "
                           f"({', '.join(f.name for f in fichiers)}) ; le premier est lu")
        f = fichiers[0]
        chemin_rel = f.relative_to(ROOT).as_posix()
        try:
            wb = load_workbook(f, data_only=True, read_only=False)
        except Exception as e:  # noqa: BLE001
            erreurs.append(f"{exercice}/{vue} : lecture de {f.name} impossible ({e})")
            continue
        for ws in wb.worksheets:
            if feuille_non_couverte(ws.title):
                non_couvertes.append(f"{exercice} / vue {vue} / {f.name} / feuille « {ws.title} »")
                continue
            lignes = lire_lignes(ws)
            forme = detecter_forme(lignes)
            if forme is None:
                toutes_anomalies.append(f"{exercice}/{vue} feuille « {ws.title} » : forme non reconnue, "
                                       f"feuille non ingérée")
                continue
            if exercice == "2024-2025" and forme == "matrice":
                forme = "matrice-revisee"
            parser = parser_blocs if forme == "blocs-lignes" else parser_matrice
            obs, anomalies, v, n = parser(lignes, vue, exercice)
            for o in obs:
                o.update({"jeu": "contours", "unite": "$", "source_fichier": chemin_rel,
                          "source_feuille": ws.title})
            toutes_obs.extend(obs)
            toutes_anomalies.extend(anomalies)
            vides.extend(v)
            negatifs.extend(n)
            couverture.append({"exercice": exercice, "vue": vue, "fichier": f.name,
                               "feuille": ws.title, "forme": forme, "nb": len(obs)})
        wb.close()


def controles_totaux(obs):
    """Somme des régions vs total Québec du fichier, par (exercice, vue, programme, mesure).
    Retourne (lignes_rapport, nb_ok, nb_ecarts, doublons)."""
    groupes = {}
    for o in obs:
        cle = (o["exercice"], o["vue"], o["programme"], o["mesure"])
        g = groupes.setdefault(cle, {"regions": defaultdict(list), "total": None})
        if o["est_total_fichier"] == "oui":
            g["total"] = o["valeur"]
        else:
            g["regions"][o["rss"]].append(o["valeur"])
    lignes, ok, ecarts, doublons = [], 0, 0, []
    for cle in sorted(groupes):
        g = groupes[cle]
        if g["total"] is None:
            continue
        somme = sum(v for liste in g["regions"].values() for v in liste)
        ecart = somme - g["total"]
        if abs(ecart) <= 0.01:
            ok += 1
        else:
            ecarts += 1
            lignes.append(f"| {' / '.join(cle)} | {g['total']:.2f} | {somme:.2f} | {ecart:+.2f} |")
        for rss, liste in g["regions"].items():
            if len(liste) > 1:
                doublons.append(f"{cle} / RSS {rss} : {len(liste)} occurrences "
                                f"(somme incluant chaque occurrence)")
    return lignes, ok, ecarts, doublons


def comparer_depenses_sad(obs, lignes_rapport):
    """Compare les cellules communes avec Depenses_SAD.xlsx (Samuel, hors Git, lecture seule)."""
    chemin = DOSSIER_SAMUEL / "Depenses_SAD.xlsx"
    if not chemin.is_file():
        lignes_rapport.append("- `Depenses_SAD.xlsx` absent du dossier hors Git : comparaison non effectuée.")
        return
    codes = {"2013-2014": "1314", "2014-2015": "1415", "2015-2016": "15-16", "2016-2017": "1617",
             "2017-2018": "1718", "2018-2019": "1819", "2019-2020": "1920", "2020-2021": "2021",
             "2021-2022": "2122", "2022-2023": "22-23"}
    wb = load_workbook(chemin, data_only=True, read_only=False)
    nos_obs = {(o["exercice"], o["programme"], o["mesure"], o["rss"] or "QC"): o["valeur"]
               for o in obs if o["vue"] == "B"}
    for exercice, code in codes.items():
        ws = next((s for s in wb.worksheets if code in normaliser(s.title)), None)
        if ws is None:
            lignes_rapport.append(f"- {exercice} : feuille « {code} » absente de Depenses_SAD.xlsx.")
            continue
        forme = detecter_forme(lire_lignes(ws))
        if forme is None:
            lignes_rapport.append(f"- {exercice} : forme de la feuille Samuel non reconnue, non comparée.")
            continue
        parser = parser_blocs if forme == "blocs-lignes" else parser_matrice
        obs_s, _, _, _ = parser(lire_lignes(ws), "B", exercice)
        communs = [(o["programme"], o["mesure"], o["rss"] or "QC") for o in obs_s
                   if (exercice, o["programme"], o["mesure"], o["rss"] or "QC") in nos_obs]
        diff = []
        for o in obs_s:
            cle = (exercice, o["programme"], o["mesure"], o["rss"] or "QC")
            if cle in nos_obs and abs(nos_obs[cle] - o["valeur"]) > 0.005:
                diff.append((cle, nos_obs[cle], o["valeur"]))
        lignes_rapport.append(f"- {exercice} (feuille « {ws.title} », forme {forme}) : "
                              f"{len(communs)} cellules communes, {len(communs) - len(diff)} identiques, "
                              f"{len(diff)} différentes.")
        for cle, a, b in diff[:10]:
            lignes_rapport.append(f"  - écart {cle} : contours={a} / Samuel={b}")
    wb.close()


def comparer_historiques_region(obs, lignes_rapport):
    """Compare « Budgets en DI-TSA » (historique_par_region.xlsx, Samuel) avec la vue D,
    colonne « Déficience intellectuelle et TSA »."""
    chemin = DOSSIER_SAMUEL / "historique_par_region.xlsx"
    if not chemin.is_file():
        lignes_rapport.append("- `historique_par_region.xlsx` absent du dossier hors Git : "
                              "comparaison non effectuée.")
        return
    wb = load_workbook(chemin, data_only=True, read_only=False)
    ws = next((s for s in wb.worksheets if "budgets en di-tsa" in normaliser(s.title)), None)
    if ws is None:
        lignes_rapport.append("- Feuille « Budgets en DI-TSA » absente de historique_par_region.xlsx.")
        wb.close()
        return
    lignes = lire_lignes(ws)
    entete = next((i for i, r in enumerate(lignes)
                   if r and "region" in normaliser(r[0]) and any(
                       re.match(r"^\d{4}-\d{4}$", str(c)) for c in r[1:])), None)
    if entete is None:
        lignes_rapport.append("- En-tête des exercices non trouvé dans « Budgets en DI-TSA ».")
        wb.close()
        return
    cols = {j: str(lignes[entete][j]) for j in range(1, len(lignes[entete]))
            if re.match(r"^\d{4}-\d{4}$", str(lignes[entete][j] or ""))}
    nos_obs = {(o["exercice"], o["rss"] or "QC"): o["valeur"] for o in obs
               if o["vue"] == "D" and o["programme"] == "Déficience intellectuelle et TSA"
               and o["mesure"] == "depense"}
    nb = diff = 0
    diffs = []
    for row in lignes[entete + 1:]:
        rss = parse_rss(normaliser(row[0] if row else None))
        if rss:
            cle_rss = rss[0]
        elif est_total_quebec(normaliser(row[0] if row else None)):
            cle_rss = "QC"
        else:
            continue
        for j, exercice in cols.items():
            v = row[j] if j < len(row) else None
            if not isinstance(v, (int, float)):
                continue
            cle = (exercice, cle_rss)
            if cle in nos_obs:
                nb += 1
                if abs(nos_obs[cle] - v) > 0.005:
                    diff += 1
                    diffs.append(f"  - écart {cle} : vue D={nos_obs[cle]} / Samuel={v}")
    lignes_rapport.append(f"- « Budgets en DI-TSA » vs vue D (colonne DI-TSA) : {nb} cellules communes, "
                          f"{nb - diff} identiques, {diff} différentes.")
    lignes_rapport.extend(diffs[:10])
    wb.close()


def ecrire_rapport(couverture, non_couvertes, anomalies, vides, negatifs, erreurs):
    """Écrit explorer/datasets/contours/rapport_controle.md."""
    obs = []  # rechargé depuis le CSV pour les contrôles
    with open(DOSSIER_SORTIE / "observations.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter=";"):
            row["valeur"] = float(row["valeur"])
            obs.append(row)
    l, ok, ecarts, doublons = controles_totaux(obs)
    r = ["# Rapport de contrôle — ingestion des Contours financiers (vues B et D)", "",
         "Généré par `explorer/build_contours.py` (lecture seule des xlsx, valeurs en cache). "
         "Données transformées sous CC BY 4.0 (© Samuel Ragot) ; code sous MIT.", "",
         "## 1. Couverture par exercice et par vue", "",
         "| Exercice | Vue | Fichier | Feuille | Forme détectée | Observations |",
         "|---|---|---|---|---|---|"]
    for c in couverture:
        r.append(f"| {c['exercice']} | {c['vue']} | {c['fichier']} | {c['feuille']} | {c['forme']} | {c['nb']} |")
    r += ["", "## 2. Totaux recalculés (somme des régions) vs total du fichier (total Québec)", "",
          f"{ok} groupes (exercice × vue × programme × mesure) sans écart (> 0,01 $), "
          f"{ecarts} avec écart :", "",
          "| Exercice / vue / programme / mesure | Total du fichier | Somme des régions | Écart |",
          "|---|---|---|---|"]
    r += l if l else ["| (aucun écart) | | | |"]
    if doublons:
        r += ["", "Doublons de régions signalés (somme incluant chaque occurrence) :", ""]
        r += [f"- {d}" for d in doublons]
    r += ["", "## 3. Cellules et lignes non reconnues ou ignorées", ""]
    r += [f"- {a}" for a in anomalies] if anomalies else ["- Aucune."]
    r += ["", "## 4. Valeurs négatives et cellules vides", "",
          f"- Cellules vides (non écrites) : {len(vides)}" + (f" — ex. {vides[:5]}" if vides else ""),
          f"- Valeurs négatives (écrites, signalées) : {len(negatifs)}"
          + (f" — {negatifs[:5]}" if negatifs else ""), ""]
    r += ["", "## 5. Erreurs de lecture", ""]
    r += [f"- {e}" for e in erreurs] if erreurs else ["- Aucune."]
    r += ["", "## 6. Comparaison avec les xlsx de Samuel (hors Git, lecture seule)", ""]
    comparer_depenses_sad(obs, r)
    comparer_historiques_region(obs, r)
    r += ["", "## 7. Non couvert", "",
          "- Vues par centre d'activités : vue A (SAD par CA × région) et vue C (dépenses par "
          "programme × CA) pour les 12 exercices.",
          "- Feuilles de 2024-2025 : « Syntése » (vue B), « Par CA_SQ_MSSS » (vue C), « Info BD » "
          "(vue D)."]
    if non_couvertes:
        r += ["", "Feuilles rencontrées et listées comme non couvertes :", ""]
        r += [f"- {n}" for n in non_couvertes]
    r += ["", "- Feuilles « matrice méthodologique » (2013-2014, 2014-2015) et documents associés.", ""]
    (DOSSIER_SORTIE / "rapport_controle.md").write_text("\n".join(r), encoding="utf-8")


def main():
    DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)
    couverture, non_couvertes, obs, anomalies, vides, negatifs, erreurs = [], [], [], [], [], [], []
    for exercice in EXERCICES:
        ingester_exercice(exercice, couverture, non_couvertes, obs, anomalies, vides, negatifs, erreurs)
    with open(DOSSIER_SORTIE / "observations.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(ENTETE_CSV)
        for o in obs:
            w.writerow([o["jeu"], o["exercice"], o["vue"], o["programme"], o["mesure"],
                        o["territoire"], o["rss"], o["unite"], o["valeur"], o["source_fichier"],
                        o["source_feuille"], o["cellule"], o["est_total"]])
    ecrire_rapport(couverture, non_couvertes, anomalies, vides, negatifs, erreurs)
    print(f"{len(obs)} observations écrites dans {DOSSIER_SORTIE / 'observations.csv'} ; "
          f"rapport dans {DOSSIER_SORTIE / 'rapport_controle.md'}")


if __name__ == "__main__":
    main()
