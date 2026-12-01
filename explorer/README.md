# Explorateur AS-485

Outils pour visualiser les rapports statistiques AS-485 (CRDITSA) du MSSS. Les fichiers
du dossier `AS485/` sont les sources de vérité : les scripts les lisent sans jamais les modifier.

## Jeux de données déclarés (`dataset.json` et registre `window.SITE`)

Chaque jeu de données du visualiseur est déclaré dans `explorer/datasets/<id>/dataset.json`
(id, titre, nom du formulaire, préfixe de nom des exports CSV, clé de citation BibTeX,
base SQLite, source, licences, et vues : pages du site et libellés de menu). Pour l'instant,
seul l'AS-485 est déclaré (`explorer/datasets/as485/dataset.json`) : aucun changement visible.

`build_site.py` (et `build_demographie.py`) lisent ces déclarations et génèrent le registre
global `explorer/site/data/site.js` : `window.SITE = { courant, datasets }`, où `courant` est
l'id du jeu exporté et `datasets` reprend toutes les déclarations. Le namespace des données
exportées est le préfixe d'export du jeu (`window.AS485` pour l'AS-485) ; `meta.js` porte aussi
l'id du jeu (`dataset`). Les pages du visualiseur (`index.html`, `temps.html`,
`demographie.html`) chargent `data/site.js` et lisent titre, en-tête, nom du formulaire,
préfixe des exports et clés de citation dans ce registre au lieu de constantes en dur.
`build_accueil.py` construit les entrées du menu consacrées aux vues déclarées dans les
`dataset.json` ; le menu injecté dans les pages du visualiseur est régénéré à partir de la
même liste.

## Étape 1 : base SQLite

```
python3 explorer/build_db.py
```

Le script produit `explorer/as485.sqlite` (environ 45 Mo, non versionnée) et
[`rapport_controle.md`](rapport_controle.md). Il faut Python 3.9 ou plus et `openpyxl`,
qui sert à lire la table des établissements de `AS485/Stats.xlsx`.

| Table ou vue | Contenu |
|---|---|
| `valeurs` | Une ligne par ligne de CSV : année, établissement, installation, page, ligne, colonne, valeur |
| `cellules` | Une valeur par cellule et par établissement, avec `ambigu = 1` pour les doublons inexpliqués |
| `cellules_region`, `cellules_quebec` | Totaux par région (RSS) et pour tout le Québec |
| `etablissements` | Nom de référence, RSS, type, successeur (CISSS/CIUSSS) et règle du lien |
| `noms_etablissements` | Libellés vus dans chaque CSV |
| `installations`, `regions`, `annees` | Tables de référence |

`page_code` est la clé de gabarit : `4`, `4-1`, `13-2`, `4A`. La sous-page 0 est omise,
donc `4-0` et `4` désignent la même page.

## Gabarits des formulaires (étape 2)

```
python3 explorer/build_gabarits.py
```

Extrait des PDF (`extract_gabarits.py`, pdfplumber) les titres de pages, en-têtes de colonnes et libellés de lignes, et les regroupe par famille de formulaires dans `explorer/gabarits/<famille>.json` :

| Famille | Exercices | Sources |
|---|---|---|
| 2010-2011 | 2010-2011 | formulaire vierge |
| 2011-2013 | 2011-2012, 2012-2013 | formulaires vierges |
| 2013-2015 | 2013-2014, 2014-2015 | formulaire vierge 2014-2015 et rapport rempli |
| 2015-2023 | 2015-2016 à 2022-2023 | rapports remplis 2020-2022 (même numérotation vérifiée pour 2015-2020) |
| 2023-2025 | 2023-2024, 2024-2025 | rapports remplis |

`explorer/gabarits/COUVERTURE.md` donne, par exercice, la part des cellules des CSV qui ont un libellé ; `couverture.py` refait ce contrôle pour un gabarit (`--detail` liste les lignes et colonnes manquantes).

## Visualiseur web (étape 3)

```
python3 explorer/build_site.py
```

Exporte la base et les gabarits dans `explorer/site/data/` (fichiers `.js`, environ 4 Mo). Ouvrir ensuite `explorer/site/index.html` : la page fonctionne directement depuis le disque, sans serveur, et sur GitHub Pages (`/explorer/site/`).

- Sélection de l'exercice, de la portée (Québec, région, établissement) et de la page. Les régions et le Québec sont des sommes des établissements.
- Un CRDITED choisi pour une année postérieure à 2015 bascule vers son CISSS/CIUSSS successeur, et inversement.
- Toute la vue est dans l'URL (`?annee=2024-2025&portee=etab&id=11045127&page=9`), d'où « Copier le lien ».
- Export CSV (séparateur `;`, UTF-8) de la page ou de toutes les pages de la vue, avec libellés.
- « Citer » : référence APA et BibTeX avec le lien stable.
- Un clic sur une valeur ouvre son évolution dans le temps.

## Contours financiers (jeu « tableau », étape 3 du plan de généralisation)

```
python3 explorer/build_contours.py        # xlsx -> datasets/contours/observations.csv + rapport_controle.md
python3 explorer/build_contours_site.py   # observations.csv + dataset.json -> site/data/contours.js
python3 explorer/build_accueil.py         # pages racine + menu (entrée « Dépenses par programmes »)
```

Ouvrir ensuite `explorer/site/contours.html` (fonctionne aussi en `file://`) : vues D et B,
mode « par exercice » (régions × programmes) et « évolution » (programmes × exercices, rupture
2015-2016 → 2016-2017 reliée avec avertissement), état dans l'URL, export CSV et « Citer ».
`build_site.py` continue d'ignorer ce jeu, qui n'est pas de type « formulaire ».

## Évolution dans le temps et thèmes (étape 4)

```
python3 explorer/build_equivalences.py   # gabarits -> equivalences/ (puis build_site.py)
```

- `equivalences/equivalences.csv` : cellules appariées d'une famille de formulaires à la suivante, d'après les
  libellés (titre de page, ligne, colonne). `equivalences/series.json` relie ces paires en séries.
  `equivalences/RAPPORT.md` donne le taux d'appariement et le contrôle de continuité ; `ruptures.csv` liste les
  sauts de plus d'un facteur 3. Corrections à la main dans `equivalences/manuelles.csv` (`methode` = `manuel`,
  ou `aucun` pour supprimer un appariement).
- Refonte de 2013-2014 : les groupes d'âge et la structure changent, les pages sont appariées à la main
  (`PAGES_MANUELLES`) et seules 3 % des cellules ont un équivalent sûr.
- `themes.json` : thèmes (logement, internat et foyers, travail, services externes, attente, population,
  santé mentale), chacun une liste de pages de la famille 2015-2023.
- `site/temps.html?vue=theme&theme=logement&col=total&portee=quebec` : lignes du thème × exercices, chaque
  valeur renvoie à la page brute de l'exercice ; `?vue=serie&serie=2013-2015:17:1.9` : une cellule, avec
  graphique. Export CSV, lien et « Citer » comme dans le visualiseur.

## Données démographiques

```
python3 explorer/build_demographie.py   # population -> site/data/population.js
```

`site/demographie.html` reconstruit les onglets « Populational data » et « Population (historical) » de
`AS485/Stats.xlsx` : portrait d'un exercice (page 23, ou pages 4A et 4B ligne 08 avant 2013-2014) avec les
colonnes calculées du classeur (45 ans et plus, part des 45 ans et plus), puis l'historique par groupe d'âge
harmonisé, la variation annuelle, la population du Québec et la prévalence (pour 1 000 habitants). Les usagers
viennent des fichiers déjà exportés par `build_site.py`. La population ne vient pas de l'AS-485 : ce sont les
estimations au 1er juillet de l'Institut de la statistique du Québec par région administrative
(`demographie/population_isq.csv`, fichier complet du 14 janvier 2026, 2011 à 2025, sommes vérifiées contre le total du
Québec). Comme dans Stats.xlsx, l'exercice N-(N+1) prend la population au 1er juillet N+1 ; la RSS 04 est la somme des
régions administratives 04 et 17. La prévalence d'un établissement n'est calculée que s'il est seul dans sa région.

## Validation

```
python3 explorer/recuperer_2014_2015.py   # pages de détail 2014-2015 (5A … 13B) reprises des PDF -> corrections/2014-2015_pdf.csv
python3 explorer/recuperer_2023_2024.py   # pages 2023-2024 reprises des PDF -> corrections/2023-2024_pdf.csv
python3 explorer/corriger_totaux.py      # totaux de délais additionnés -> corrections/valeurs.csv
python3 explorer/build_db.py
python3 explorer/valider.py               # -> validation/RAPPORT.md (Stats.xlsx, PDF, valeurs aberrantes)
python3 explorer/verifier_visualiseur.py  # échantillon aléatoire affiché dans le visualiseur (Node + Playwright)
```

- `valeurs_pdf.py` lit les valeurs des rapports PDF remplis (texte avec pdfplumber ; OCR Tesseract pour les PDF numérisés de 2022-2023, mis en cache dans `validation/cache_ocr/`, non versionné).
- `corrections/` : `2023-2024_pdf.csv` remplace, par établissement, les pages 9, 11, 13 à 15 du CSV 2023-2024 (lignes croisées dans le CSV publié) ; `valeurs.csv` contient les corrections ponctuelles (avec la valeur publiée et une note), signalées par « * » dans le visualiseur. La table `valeurs` garde toujours le CSV tel que publié ; la vue `cellules_brutes` donne les valeurs avant corrections ponctuelles.
