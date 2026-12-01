#!/usr/bin/env python3
"""Table d'équivalence des cellules entre familles de formulaires AS-485.

Les numéros de page, de ligne et de colonne changent d'une famille à l'autre (2010-2011,
2011-2013, 2013-2015, 2015-2023, 2023-2025). Pour suivre une même donnée dans le temps, on apparie
chaque famille à la précédente :
  1. pages : titre normalisé le plus semblable (seuil 0,6) ;
  2. lignes : alignement de la suite des libellés normalisés de la page (difflib), ce qui garde
     l'ordre (DI avant TSA, etc.) ; les libellés différents sont appariés seulement s'ils se
     ressemblent (ratio ≥ 0,75) ;
  3. colonnes : libellé normalisé (« 0 - 4 ans » = « 0 à 4 ans ») ; sinon même numéro si la page a
     le même nombre de colonnes et que les autres colonnes concordent par leur numéro.

Une « série » relie les cellules appariées de proche en proche. Son identifiant est la cellule la
plus ancienne (famille:page:ligne:colonne).

Sorties :
    explorer/equivalences/equivalences.csv   une ligne par cellule appariée entre deux familles
    explorer/equivalences/series.json        pour chaque famille, cellule -> série
    explorer/equivalences/RAPPORT.md         taux d'appariement et contrôle de continuité
    explorer/equivalences/ruptures.csv       séries dont le total québécois change de plus d'un facteur 3
                                             entre le dernier exercice d'une famille et le premier de la suivante
Les corrections manuelles vont dans explorer/equivalences/manuelles.csv (mêmes colonnes ;
methode = « manuel » remplace l'appariement automatique de la cellule de destination, « aucun »
le supprime).

Usage :
    python3 explorer/build_equivalences.py
"""
from __future__ import annotations

import csv
import difflib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAB = ROOT / "explorer" / "gabarits"
OUT = ROOT / "explorer" / "equivalences"
FAMILLES = ["2010-2011", "2011-2013", "2013-2015", "2015-2023", "2023-2025"]
CHAMPS = ["famille_a", "page_a", "ligne_a", "colonne_a", "famille_b", "page_b", "ligne_b", "colonne_b",
          "methode", "score"]


def norm(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"\b(c|l)\s*\.?\s*0*(\d+)", r"\1\2", s)           # L.01 -> l1, C 01 -> c1
    s = re.sub(r"\bcrditsa\b|\bcrdited\b|\bcrdi\b", "crdi", s)
    s = re.sub(r"troubles? envahissants? du developpement|troubles? du spectre de l'autisme|\bted\b", "tsa", s)
    s = re.sub(r"deficience intellectuelle", "di", s)
    s = re.sub(r"\bdi\s*(?:et|ou)\s*(?:un\s+)?tsa\b", "ditsa", s)
    s = re.sub(r"\bs-c/a\b|sous-centres? d'activites", "sca", s)
    s = re.sub(r"\(du 1er avril au 31 mars\)|du 1er avril au 31 mars|\(au 31 mars\)|au 31 mars", " ", s)
    s = re.sub(r"(\d+)\s*(?:-|a)\s*(\d+)\s*ans", r"\1-\2 ans", s)   # 0 - 4 ans / 0 à 4 ans
    s = re.sub(r"[^a-z0-9+\- ]", " ", s)
    s = re.sub(r"\b(page|de|des|du|la|le|les|en|et|d|l|a|au|aux|par|pour|un|une)\b", " ", s)
    mots = s.replace("–", " ").split()
    return " ".join(m for i, m in enumerate(mots) if i == 0 or m != mots[i - 1])   # « di di » -> « di »


def ratio(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()


def lignes_page(p):
    out = []
    for b in p["blocs"]:
        for ln, info in sorted(b["lignes"].items(), key=lambda kv: int(kv[0])):
            out.append((int(ln), norm(info["libelle"]), b["colonnes"]))
    return out


# Refonte de 2013 : les titres changent trop pour être appariés automatiquement. Paires de pages
# établies d'après les titres ; les lignes restent appariées par leurs libellés.
PAGES_MANUELLES = {
    ("2011-2013", "2013-2015"): {"12": "6", "13A": "7A", "13B": "7B", "13T": "7T", "23": "10", "18": "12",
                                 "19": "13", "21": "14", "22": "15", "7": "22", "24": "24", "25": "26"},
}
CLIENTELE = re.compile(r"\b(ditsa|di|tsa)\b")


def score_titres(cb, tb, ca, ta):
    r = ratio(tb, ta)
    if set(CLIENTELE.findall(tb)) != set(CLIENTELE.findall(ta)):
        r -= 0.2                       # DI, TSA et DITSA ne se mélangent pas
    if cb == ca:
        r += 0.05
    return r


def apparier_pages(ga, gb, fa, fb):
    """Pour chaque page de gb, la page de ga au titre le plus semblable."""
    manuelles = PAGES_MANUELLES.get((fa, fb))
    if manuelles is not None:
        return {cb: (ca, 1.0) for cb, ca in manuelles.items() if cb in gb["pages"] and ca in ga["pages"]}
    res = {}
    for cb, pb in gb["pages"].items():
        tb = norm(pb["titre"])
        if not tb or not pb["blocs"]:
            continue
        meilleur = max(((score_titres(cb, tb, ca, norm(pa["titre"])), ca) for ca, pa in ga["pages"].items()
                        if pa["blocs"] and pa["titre"]), default=(0, None))
        if meilleur[0] >= 0.6:
            res[cb] = (meilleur[1], round(min(meilleur[0], 1), 2))
    return res


def apparier_lignes(la, lb):
    """Alignement ordonné des libellés ; renvoie [(ligne_a, ligne_b, score)]."""
    sa, sb = [x[1] for x in la], [x[1] for x in lb]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_opcodes():
        if op == "equal":
            out += [(la[i1 + k], lb[j1 + k], 1.0) for k in range(i2 - i1)]
        elif op == "replace":
            # apparier dans l'ordre les libellés qui se ressemblent
            i = i1
            for j in range(j1, j2):
                for k in range(i, i2):
                    r = ratio(sa[k], sb[j])
                    if r >= 0.75:
                        out.append((la[k], lb[j], round(r, 2)))
                        i = k + 1
                        break
    return out


def apparier_colonnes(ca, cb):
    """ca, cb : {numéro: libellé}. Renvoie {col_b: col_a}."""
    na = {int(k): norm(v) for k, v in ca.items()}
    nb = {int(k): norm(v) for k, v in cb.items()}
    res = {}
    def cle(v):                      # « total », « total c1 c8 », « total (c.1 à c.7) » : même colonne
        return "total" if v.startswith("total") else v
    un_total = (sum(cle(v) == "total" for v in na.values()) == 1 ==
                sum(cle(v) == "total" for v in nb.values()))
    for kb, vb in nb.items():
        cand = [ka for ka, va in na.items() if va and va == vb]
        if not cand and un_total:
            cand = [ka for ka, va in na.items() if va and cle(va) == cle(vb)]
        if len(cand) == 1:
            res[kb] = cand[0]
    # libellés bruités : même numéro si la structure est la même et que le reste concorde par numéro
    if len(na) == len(nb) and all(ka == kb for kb, ka in res.items()):
        for kb in nb:
            res.setdefault(kb, kb if kb in na else None)
    return {k: v for k, v in res.items() if v is not None}


def main():
    fam = {f: json.loads((GAB / f"{f}.json").read_text(encoding="utf-8")) for f in FAMILLES}
    lignes = []
    for fa, fb in zip(FAMILLES, FAMILLES[1:]):
        ga, gb = fam[fa], fam[fb]
        for cb, (ca, sp) in apparier_pages(ga, gb, fa, fb).items():
            la, lb = lignes_page(ga["pages"][ca]), lignes_page(gb["pages"][cb])
            for (na, _, cola), (nb, _, colb), sl in apparier_lignes(la, lb):
                for kb, ka in apparier_colonnes(cola, colb).items():
                    lignes.append({"famille_a": fa, "page_a": ca, "ligne_a": na, "colonne_a": ka,
                                   "famille_b": fb, "page_b": cb, "ligne_b": nb, "colonne_b": kb,
                                   "methode": "auto", "score": round(min(sp, sl), 2)})
    # corrections manuelles
    man = OUT / "manuelles.csv"
    if man.exists():
        with open(man, encoding="utf-8") as fh:
            m = [r for r in csv.DictReader(fh, delimiter=";")]
        cles = {(r["famille_b"], r["page_b"], str(r["ligne_b"]), str(r["colonne_b"])) for r in m}
        lignes = [r for r in lignes if (r["famille_b"], r["page_b"], str(r["ligne_b"]), str(r["colonne_b"]))
                  not in cles] + [r for r in m if r["methode"] != "aucun"]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "equivalences.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CHAMPS, delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    if not man.exists():
        with open(man, "w", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=CHAMPS, delimiter=";").writeheader()

    # séries : chaque cellule de chaque famille ; une cellule appariée hérite de la série de sa source
    precedent = {(r["famille_b"], r["page_b"], int(r["ligne_b"]), int(r["colonne_b"])):
                 (r["famille_a"], r["page_a"], int(r["ligne_a"]), int(r["colonne_a"])) for r in lignes}
    series = {}
    for f in FAMILLES:
        series[f] = {}
        for code, p in fam[f]["pages"].items():
            for b in p["blocs"]:
                for ln in b["lignes"]:
                    for col in b["colonnes"]:
                        k = (f, code, int(ln), int(col))
                        src = precedent.get(k)
                        sid = series[src[0]].get(f"{src[1]}:{src[2]}.{src[3]}") if src else None
                        series[f][f"{code}:{ln}.{col}"] = sid or f"{f}:{code}:{ln}.{col}"
    (OUT / "series.json").write_text(json.dumps(series, ensure_ascii=False, separators=(",", ":")),
                                     encoding="utf-8")
    rapport(fam, lignes, series)
    return lignes, series


def rapport(fam, lignes, series):
    """Taux d'appariement, et continuité des totaux québécois au passage d'une famille à l'autre."""
    import sqlite3
    L = ["# Équivalences entre familles de formulaires\n",
         "Produit par `explorer/build_equivalences.py`. Une cellule appariée continue la série de la cellule "
         "équivalente de la famille précédente.\n",
         "| Passage | Cellules appariées | Cellules de la famille | Taux |", "|---|---:|---:|---:|"]
    for fa, fb in zip(FAMILLES, FAMILLES[1:]):
        n = sum(1 for r in lignes if r["famille_b"] == fb)
        tot = len(series[fb])
        L.append(f"| {fa} → {fb} | {n} | {tot} | {n / tot:.0%} |")
        print(f"{fa} -> {fb} : {n} cellules appariées sur {tot} ({n / tot:.0%})")
    db = ROOT / "explorer" / "as485.sqlite"
    if db.exists():
        con = sqlite3.connect(db)

        def total(annee, p, l, c):
            return con.execute("SELECT SUM(valeur) FROM cellules WHERE annee=? AND page_code=? AND ligne=? "
                               "AND colonne=?", (annee, p, l, c)).fetchone()[0]

        def libelle(f, p, l):
            for b in fam[f]["pages"][p]["blocs"]:
                if str(l) in b["lignes"]:
                    return b["lignes"][str(l)]["libelle"] or ""
            return ""
        n = ok = 0
        ruptures = []
        for r in lignes:
            fa, fb = r["famille_a"], r["famille_b"]
            ya, yb = fam[fa]["annees"][-1], fam[fb]["annees"][0]
            lib = libelle(fa, r["page_a"], int(r["ligne_a"]))
            if re.search(r"moyen|médian|durée|taux|délai|%", lib, re.I):
                continue
            a = total(ya, r["page_a"], int(r["ligne_a"]), int(r["colonne_a"]))
            b = total(yb, r["page_b"], int(r["ligne_b"]), int(r["colonne_b"]))
            if a is None or b is None or max(a, b) < 30:
                continue
            n += 1
            if 1 / 3 <= (b + 1) / (a + 1) <= 3:
                ok += 1
            else:
                ruptures.append((ya, r["page_a"], r["ligne_a"], r["colonne_a"], yb, r["page_b"], r["ligne_b"],
                                 r["colonne_b"], a, b, lib))
        with open(OUT / "ruptures.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["exercice_a", "page_a", "ligne_a", "colonne_a", "exercice_b", "page_b", "ligne_b",
                        "colonne_b", "total_quebec_a", "total_quebec_b", "libelle"])
            w.writerows(ruptures)
        L += ["", "## Continuité\n",
              f"Pour {n} cellules appariées de comptage (sans moyennes, médianes, durées ni taux) dont le total "
              f"québécois atteint 30, le total du premier exercice de la nouvelle famille reste à moins d'un "
              f"facteur 3 de celui du dernier exercice de la précédente dans {ok} cas ({ok / max(n, 1):.0%}). "
              f"Les {len(ruptures)} autres sont dans `ruptures.csv` : changements de définition (par exemple les "
              "jours de présence de la page 14 en 2015-2016), vraies variations, ou appariements à revoir. "
              "Une correction se fait dans `manuelles.csv`.\n"]
    (OUT / "RAPPORT.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
