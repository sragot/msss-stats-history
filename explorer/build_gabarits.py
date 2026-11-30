#!/usr/bin/env python3
"""Construit les gabarits JSON par famille de formulaires et le rapport de couverture.

Pour chaque famille, les libellés sont extraits de plusieurs PDF (formulaire vierge ou
rapports remplis) puis fusionnés : une ligne absente du premier PDF est prise dans le suivant.

Sorties :
    explorer/gabarits/<famille>.json
    explorer/gabarits/COUVERTURE.md

Usage :
    python3 explorer/build_gabarits.py
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from couverture import couverture  # noqa: E402
from extract_gabarits import extract  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "explorer" / "gabarits"
DB = ROOT / "explorer" / "as485.sqlite"

# Familles : années couvertes et PDF sources, du plus fiable au moins fiable.
FAMILLES = {
    "2010-2011": {
        "annees": ["2010-2011"],
        "sources": ["AS485/2010-2011/AS-485-2010-11-FORMULAIRE.pdf"],
        "note": "Formulaire vierge 2010-2011.",
        # le formulaire imprime « Page 01 » et « Page 01 SUITE », la BD les code 1A et 1B
        "alias": {"1A": "1", "1B": "1", "6T": "6"},
    },
    "2011-2013": {
        "annees": ["2011-2012", "2012-2013"],
        "sources": ["AS485/2012-2013/AS-485-2012-13-FORMULAIRE.pdf",
                    "AS485/2011-2012/AS-485-2011-12-FORMULAIRE.pdf"],
        "note": "Formulaires vierges 2011-2012 et 2012-2013.",
    },
    "2013-2015": {
        "annees": ["2013-2014", "2014-2015"],
        "sources": ["AS485/2014-2015/AS-485-2014-2015-11044922-CRDITED-DE-MONTREAL.pdf",
                    "AS485/2014-2015/AS-485-2014-15-FORMULAIRE.pdf"],
        "note": "Formulaire vierge 2014-2015 et rapport rempli du CRDITED de Montréal.",
    },
    "2015-2023": {
        "annees": ["2015-2016", "2016-2017", "2017-2018", "2018-2019", "2019-2020",
                   "2020-2021", "2021-2022", "2022-2023"],
        "sources": ["AS485/2021-2022/AS-485_2021-2022_02_11045127.pdf",
                    "AS485/2020-2021/AS-485-2020-2021-11045127.pdf",
                    "AS485/2021-2022/AS-485_2021-2022_06_11045184.pdf"],
        "note": ("Rapports remplis 2020-2021 et 2021-2022. Aucun formulaire n'existe pour 2015-2016 à "
                 "2019-2020 : ces années suivent la même numérotation (vérifié par la couverture "
                 "ci-dessous) et leurs libellés sont repris de 2020-2022."),
    },
    "2023-2025": {
        "annees": ["2023-2024", "2024-2025"],
        "sources": ["AS485/2024-2025/AS-485_2024-2025_02_11045127.pdf",
                    "AS485/2023-2024/AS-485_23-24_02_11045127.pdf",
                    "AS485/2024-2025/AS-485_2024-2025_06_11045184.pdf"],
        "note": "Rapports remplis 2023-2024 et 2024-2025.",
    },
}


def merge_into(base: dict, extra: dict):
    for code, page in extra["pages"].items():
        if code not in base["pages"]:
            base["pages"][code] = page
            continue
        bp = base["pages"][code]
        bp["titre"] = bp["titre"] or page["titre"]
        known = {ln for b in bp["blocs"] for ln in b["lignes"]}
        for b in page["blocs"]:
            missing = {k: v for k, v in b["lignes"].items() if k not in known}
            if missing:
                bp["blocs"].append({**b, "lignes": missing})
                known |= set(missing)
            # compléter des en-têtes de colonnes vides
            for bb in bp["blocs"]:
                if set(bb["lignes"]) & set(b["lignes"]):
                    for c, lab in b["colonnes"].items():
                        if lab and not bb["colonnes"].get(c):
                            bb["colonnes"][c] = lab
        for bb in bp["blocs"]:
            bb["lignes"] = dict(sorted(bb["lignes"].items(), key=lambda kv: int(kv[0])))
        bp["blocs"].sort(key=lambda b: min(int(k) for k in b["lignes"]))


def nettoyer_entetes(g: dict):
    """Un en-tête qui se termine par l'en-tête d'un autre bloc de la famille (« externe par s-c/a
    0 à 4 ans » / « 0 à 4 ans ») a capté une partie du titre de la page : on garde la fin."""
    for _ in range(3):   # un en-tête « coupé » peut lui-même servir de fin à un autre
        connus = {lab for p in g["pages"].values() for b in p["blocs"] for lab in b["colonnes"].values() if lab}
        _nettoyer(g, connus)


def _nettoyer(g, connus):
    for p in g["pages"].values():
        for b in p["blocs"]:
            for c, lab in b["colonnes"].items():
                if not lab:
                    continue
                # le morceau retiré doit commencer par une lettre (« 0 à 4 ans » reste intact)
                fins = [k for k in connus if len(k) >= 4 and k != lab and lab.endswith(" " + k)
                        and re.match(r"[A-Za-zÀ-ÿ]", lab)]
                if fins:
                    b["colonnes"][c] = max(fins, key=len)


def page_key(code):
    import re
    m = re.match(r"^(\d+)([A-Z]?)(?:-(\d+))?$", code)
    return (int(m.group(1)), m.group(2), int(m.group(3) or 0)) if m else (999, code, 0)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    all_src = sorted({s for f in FAMILLES.values() for s in f["sources"]})
    with ProcessPoolExecutor() as ex:
        extracted = dict(zip(all_src, ex.map(extract, [ROOT / s for s in all_src])))

    con = sqlite3.connect(DB)
    lines = ["# Couverture des gabarits AS-485\n",
             "Produit par `explorer/build_gabarits.py`. Pour chaque exercice : part des cellules des CSV "
             "dont la page, la ligne et la colonne ont un libellé dans le gabarit de la famille. Les cellules "
             "sans libellé s'affichent quand même dans le visualiseur, avec leur numéro (« L12 C3 »).\n",
             "| Famille | Exercice | Cellules | Page connue | Ligne connue | Colonne connue |",
             "|---|---|---:|---:|---:|---:|"]
    details = []
    for fam, cfg in FAMILLES.items():
        g = {"famille": fam, "annees": cfg["annees"], "note": cfg["note"],
             "alias": cfg.get("alias", {}), "source": [], "pages": {}}
        for s in cfg["sources"]:
            e = extracted[s]
            g["source"].append(s)
            merge_into(g, json.loads(json.dumps(e)))
        nettoyer_entetes(g)
        g["pages"] = dict(sorted(g["pages"].items(), key=lambda kv: page_key(kv[0])))
        (OUT / f"{fam}.json").write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
        for annee in cfg["annees"]:
            stats, manques = couverture(g, annee, con)
            t = [sum(s[i] for s in stats.values()) for i in range(4)]
            lines.append(f"| {fam} | {annee} | {t[0]} | {t[1]/t[0]:.0%} | {t[2]/t[0]:.0%} | {t[3]/t[0]:.0%} |")
            if annee == cfg["annees"][-1]:
                for page in sorted(manques, key=page_key):
                    m = sorted(manques[page], key=lambda x: (len(x), x))
                    details.append(f"| {fam} | {page} | {stats[page][0]} | {len(m)} | "
                                   f"{' '.join(m[:12])}{' …' if len(m) > 12 else ''} |")
        print(f"{fam}: {len(g['pages'])} pages", file=sys.stderr)
    lines += ["", "## Lacunes (dernier exercice de chaque famille)\n",
              "| Famille | Page | Cellules | Manques | Exemples |", "|---|---|---:|---:|---|"] + details
    lines += ["", "Les pages 1 et 2 listent les installations : leurs lignes n'ont pas de libellé dans le "
              "formulaire, seulement un numéro.\n"]
    (OUT / "COUVERTURE.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
