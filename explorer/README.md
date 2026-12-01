# Explorateur AS-485

Outils pour visualiser les rapports statistiques AS-485 (CRDITSA) du MSSS. Les fichiers
du dossier `AS485/` sont les sources de vérité : les scripts les lisent sans jamais les modifier.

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
