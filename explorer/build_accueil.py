#!/usr/bin/env python3
"""Page d'accueil du dépôt (index.html à la racine, servie par GitHub Pages).

Compte, pour chaque dossier de rapports, les exercices et les fichiers CSV/PDF présents sur la
branche courante (git ls-tree), puis écrit index.html. À relancer quand des fichiers sont ajoutés.

Usage :
    python3 explorer/build_accueil.py
"""
from __future__ import annotations

import html
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DEPOT = "https://github.com/sragot/msss-stats-history"
SOURCE = ("https://www.quebec.ca/sante/systeme-et-services-de-sante/organisation-des-services/"
          "donnees-systeme-sante-quebecois-services/rapports-statistiques-annuels")

RAPPORTS = [
    ("AS485", "AS-485", "Centres de réadaptation en déficience intellectuelle et en trouble du spectre de l'autisme"),
    ("AS484", "AS-484", "Centres de réadaptation en déficience physique"),
    ("AS481", "AS-481", "Centres de réadaptation en dépendance"),
    ("AS480", "AS-480", "Centres de protection de l'enfance et de la jeunesse et réadaptation jeunesse"),
    ("AS478", "AS-478", "Centres hospitaliers, CHSLD et CLSC"),
    ("Contours financiers", "Contours financiers", "Contours financiers des établissements et manuel de gestion financière"),
    ("Comptes de la santé", "Comptes de la santé", "Publications annuelles des comptes de la santé"),
]
ANNEE = re.compile(r"^(20\d\d)-(20\d\d)$")


def inventaire():
    out = subprocess.run(["git", "-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", "HEAD"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    fichiers, annees = defaultdict(Counter), defaultdict(set)
    for chemin in out:
        parties = chemin.split("/")
        if len(parties) < 2:
            continue
        top = parties[0]
        fichiers[top][chemin.rsplit(".", 1)[-1].lower()] += 1
        if len(parties) > 2 and ANNEE.match(parties[1]):
            annees[top].add(parties[1])
    return fichiers, annees


def commit():
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%h %cs"], cwd=ROOT, capture_output=True, text=True,
                           check=True).stdout.split()
        return r[0], r[1]
    except Exception:  # noqa: BLE001
        return "", ""


def carte(dossier, code, sujet, fichiers, annees):
    f, a = fichiers.get(dossier, Counter()), sorted(annees.get(dossier, ()))
    donnees = f["csv"] + f["zip"] + f["xlsx"] + f["xls"]
    periode = f"{a[0]} à {a[-1]}" if a else "Plusieurs années"
    lien = f"{DEPOT}/tree/main/{quote(dossier)}"
    explo = ""
    if dossier == "AS485":
        explo = ('<p class="explo"><a class="btn" href="explorer/site/">Explorer les pages</a> '
                 '<a class="btn sec" href="explorer/site/temps.html">Évolution et thèmes</a></p>')
    return f"""
      <article class="carte{' vedette' if explo else ''}">
        <h3>{html.escape(code)}</h3>
        <p class="sujet">{html.escape(sujet)}</p>
        <dl>
          <div><dt>Exercices</dt><dd>{html.escape(periode)}{f' ({len(a)})' if a else ''}</dd></div>
          {f'<div><dt>Bases de données</dt><dd>{donnees}</dd></div>' if donnees else ''}
          <div><dt>Rapports PDF</dt><dd>{f['pdf']}</dd></div>
        </dl>
        {explo}
        <p><a href="{lien}">Voir les fichiers sur GitHub</a></p>
      </article>"""


def main():
    fichiers, annees = inventaire()
    h, date = commit()
    total_pdf = sum(fichiers[d]["pdf"] for d, *_ in RAPPORTS)
    total_bd = sum(fichiers[d][e] for d, *_ in RAPPORTS for e in ("csv", "zip", "xlsx", "xls"))
    cartes = "".join(carte(d, c, s, fichiers, annees) for d, c, s in RAPPORTS)
    page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Statistiques MSSS archivées</title>
<meta name="description" content="Miroir d'archive des rapports statistiques annuels du MSSS (AS-478, AS-480, AS-481, AS-484, AS-485) et explorateur interactif de l'AS-485.">
<style>
:root {{
  --encre: #1b1f24; --doux: #5b6470; --trait: #d3d9df; --fond: #eef1f4; --feuille: #ffffff;
  --accent: #1f4e79; --accent-doux: #e8f1fb; --vedette: #f6f9fc;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --encre: #e6e9ed; --doux: #a3acb7; --trait: #36404b; --fond: #14181d; --feuille: #1c2229;
    --accent: #8ab8e6; --accent-doux: #22303f; --vedette: #1f2730;
  }}
}}
:root[data-theme="dark"] {{
  --encre: #e6e9ed; --doux: #a3acb7; --trait: #36404b; --fond: #14181d; --feuille: #1c2229;
  --accent: #8ab8e6; --accent-doux: #22303f; --vedette: #1f2730;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font: 16px/1.55 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  color: var(--encre); background: var(--fond); }}
a {{ color: var(--accent); }}
.contenu {{ max-width: 1080px; margin: 0 auto; padding: 0 16px; }}
header {{ background: #1f4e79; color: #fff; padding: 48px 0 40px; }}
header h1 {{ font-size: clamp(26px, 4vw, 38px); margin: 0 0 8px; line-height: 1.2; }}
header p {{ margin: 0 0 20px; max-width: 46em; opacity: .92; }}
header .btn {{ background: #fff; color: #1f4e79; }}
header .btn.sec {{ background: transparent; color: #fff; border-color: #fff8; }}
.chiffres {{ display: flex; flex-wrap: wrap; gap: 8px 28px; margin-top: 24px; font-size: 14px; opacity: .9; }}
.chiffres strong {{ font-size: 20px; display: block; }}
.btn {{ display: inline-block; padding: 8px 16px; border-radius: 6px; text-decoration: none; font-weight: 600;
  border: 1px solid transparent; background: var(--accent); color: var(--feuille); margin: 4px 8px 4px 0; font-size: 15px; }}
.btn.sec {{ background: transparent; color: var(--accent); border-color: var(--accent); }}
main section {{ padding: 36px 0 8px; }}
h2 {{ font-size: 22px; margin: 0 0 6px; }}
.intro {{ color: var(--doux); margin: 0 0 20px; max-width: 48em; }}
.grille {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 16px; }}
.carte {{ background: var(--feuille); border: 1px solid var(--trait); border-radius: 8px; padding: 18px 20px; }}
.carte.vedette {{ grid-column: 1 / -1; background: var(--vedette); border-color: var(--accent); }}
.carte h3 {{ margin: 0; font-size: 19px; }}
.carte .sujet {{ color: var(--doux); margin: 2px 0 12px; }}
.carte dl {{ display: flex; flex-wrap: wrap; gap: 4px 24px; margin: 0 0 12px; font-size: 14px; }}
.carte dt {{ color: var(--doux); font-size: 12px; }}
.carte dd {{ margin: 0; font-weight: 600; font-variant-numeric: tabular-nums; }}
.carte p {{ margin: 6px 0 0; font-size: 14px; }}
.fonctions {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 12px 24px;
  padding: 0; list-style: none; margin: 0; }}
.fonctions li {{ background: var(--feuille); border: 1px solid var(--trait); border-radius: 8px; padding: 14px 16px; }}
.fonctions strong {{ display: block; margin-bottom: 2px; }}
.fonctions span {{ color: var(--doux); font-size: 14px; }}
.notes {{ background: var(--accent-doux); border-radius: 8px; padding: 16px 20px; font-size: 15px; }}
.notes p {{ margin: 0 0 8px; }} .notes p:last-child {{ margin: 0; }}
.texte {{ max-width: 50em; }}
.texte p {{ margin: 0 0 12px; }}
.parties {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }}
.parties article {{ background: var(--feuille); border: 1px solid var(--trait); border-radius: 8px;
  padding: 18px 20px; display: flex; flex-direction: column; }}
.parties article p:last-child {{ margin-top: auto; padding-top: 8px; }}
.parties h3 {{ margin: 0 0 8px; font-size: 18px; }}
.parties p {{ margin: 0 0 8px; font-size: 15px; }}
.etiquette {{ color: var(--accent); font-size: 13px !important; font-weight: 600; text-transform: uppercase;
  letter-spacing: .04em; }}
footer {{ color: var(--doux); font-size: 13px; padding: 32px 0 40px; }}
code {{ font-size: .92em; }}
</style>
</head>
<body>
<header>
  <div class="contenu">
    <h1>Rapports statistiques annuels du MSSS, archivés</h1>
    <p>Miroir versionné des fichiers publics du ministère de la Santé et des Services sociaux du Québec&nbsp;:
      bases de données et rapports PDF par établissement, de 2010-2011 à aujourd'hui, avec un explorateur
      interactif pour l'AS-485.</p>
    <a class="btn" href="explorer/site/">Explorateur AS-485</a>
    <a class="btn sec" href="explorer/site/temps.html">Évolution et thèmes</a>
    <a class="btn sec" href="{DEPOT}">Dépôt GitHub</a>
    <div class="chiffres">
      <div><strong>{len(RAPPORTS)}</strong>séries de publications</div>
      <div><strong>{total_bd}</strong>bases de données</div>
      <div><strong>{total_pdf:,}</strong>rapports PDF</div>
    </div>
  </div>
</header>
<main class="contenu">
  <section>
    <h2>De quoi s'agit-il ?</h2>
    <div class="texte">
      <p>Chaque année, les établissements du réseau de la santé et des services sociaux du Québec remplissent des
        <strong>rapports statistiques annuels</strong> : des formulaires normalisés (AS-478, AS-480, AS-481,
        AS-484, AS-485) qui décrivent leurs activités — usagers desservis, places et jours de présence,
        admissions et départs, lieux de résidence, intégration au travail, demandes de services, listes et délais
        d'attente. Le ministère de la Santé et des Services sociaux (MSSS) publie ensuite, pour chaque exercice
        financier, une base de données qui regroupe tous les établissements et les rapports PDF de chacun.</p>
      <p>Ce dépôt rassemble ces publications depuis 2010-2011, ainsi que les Contours financiers et les Comptes
        de la santé, et ajoute des outils pour les lire et les comparer.</p>
    </div>
  </section>
  <section>
    <h2>Pourquoi ce dépôt ?</h2>
    <div class="texte">
      <p><strong>Garder une trace.</strong> La page du MSSS ne présente plus que les exercices récents (depuis
        2020-2021) ; les fichiers plus anciens sont difficiles à retrouver et peuvent disparaître. Ici, chaque
        fichier est conservé tel que publié, daté et versionné, et reste lisible hors ligne.</p>
      <p><strong>Rendre les années comparables.</strong> D'un exercice à l'autre, le formulaire change (pages
        renumérotées, groupes d'âge redéfinis), les fichiers changent de format, et les établissements ont été
        fusionnés dans les CISSS et CIUSSS en 2015. Comparer 2012 et 2024 demande donc de reconstituer les
        formulaires et de relier les données équivalentes.</p>
      <p><strong>Vérifier les chiffres.</strong> En recoupant les bases de données et les rapports PDF, on repère
        les erreurs des fichiers publiés ; elles sont documentées et corrigées à part, sans toucher aux
        originaux.</p>
    </div>
  </section>
  <section>
    <h2>Les trois parties du dépôt</h2>
    <div class="parties">
      <article>
        <p class="etiquette">1 · Archives statiques</p>
        <h3>Les fichiers tels que publiés</h3>
        <p>Un dossier par rapport, un sous-dossier par exercice : la base de données (CSV, parfois dans un ZIP)
          et les rapports PDF par établissement. Rien n'y est modifié. Tous les rapports sont concernés.</p>
        <p><a class="btn sec" href="#rapports">Voir la liste des rapports</a></p>
      </article>
      <article>
        <p class="etiquette">2 · Visualisation dynamique</p>
        <h3>L'explorateur de formulaires AS-485</h3>
        <p>Les pages du formulaire AS-485 reconstituées pour les 15 exercices, avec leurs libellés : choisissez
          l'exercice, la page et la portée (Québec, région ou établissement, avant ou après la réforme de 2015).
          Lien stable, export CSV et référence à citer pour chaque vue.</p>
        <p><a class="btn" href="explorer/site/">Ouvrir l'explorateur</a></p>
      </article>
      <article>
        <p class="etiquette">3 · Vue thématique</p>
        <h3>L'évolution dans le temps</h3>
        <p>Les données AS-485 regroupées par thème (logement, internat et foyers, travail, services externes,
          listes d'attente, population, santé mentale) et suivies d'un exercice à l'autre malgré les changements
          de formulaire. Chaque valeur renvoie à la page brute d'où elle vient.</p>
        <p><a class="btn" href="explorer/site/temps.html">Ouvrir les thèmes</a></p>
      </article>
    </div>
  </section>
  <section>
    <h2>Utiliser ces données</h2>
    <div class="notes">
      <p>Ce dépôt est un miroir fidèle, pas une publication scientifique : la source est le MSSS
        (<a href="{SOURCE}">page des rapports statistiques annuels</a>). Citez le MSSS et l'exercice ; le bouton
        « Citer » de l'explorateur produit la référence.</p>
      <p>Les fichiers publiés ne sont jamais modifiés. Les corrections de l'explorateur AS-485 (pages reprises
        des PDF, totaux additionnés par erreur) sont dans <a href="{DEPOT}/tree/main/explorer/corrections">
        <code>explorer/corrections/</code></a>, et la validation dans
        <a href="{DEPOT}/blob/main/explorer/validation/RAPPORT.md"><code>explorer/validation/RAPPORT.md</code></a>.</p>
      <p>Licence : le travail de transformation (gabarits, équivalences, corrections, données du visualiseur et
        exports) est sous licence <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">CC BY 4.0</a>,
        © Samuel Ragot ; le code est sous licence MIT. Les fichiers du MSSS restent soumis aux conditions du MSSS.
        Toute réutilisation crédite le MSSS pour les données et Samuel Ragot pour la transformation
        (<a href="{DEPOT}/blob/main/LICENCE-DONNEES.md"><code>LICENCE-DONNEES.md</code></a>).</p>
      <p>Mise à jour des fichiers : voir <a href="{DEPOT}/blob/main/MISE-A-JOUR.md"><code>MISE-A-JOUR.md</code></a>.</p>
    </div>
  </section>
  <section id="rapports">
    <h2>Rapports archivés</h2>
    <p class="intro">Par exercice financier : la base de données publiée et les rapports PDF remplis par les
      établissements.</p>
    <div class="grille">{cartes}
    </div>
  </section>
</main>
<footer class="contenu">
  Données : Ministère de la Santé et des Services sociaux du Québec. Transformation : Samuel Ragot,
  <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">CC BY 4.0</a>. Page générée par
  <code>explorer/build_accueil.py</code>{f" au commit {h} ({date})" if h else ""}.
</footer>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page.replace(f"{total_pdf:,}", f"{total_pdf:,}".replace(",", " ")),
                                     encoding="utf-8")
    print(f"index.html écrit : {len(RAPPORTS)} séries, {total_bd} bases de données, {total_pdf} PDF")


if __name__ == "__main__":
    main()
