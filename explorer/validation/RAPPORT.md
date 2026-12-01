# Validation de la base AS-485

Produit par `explorer/valider.py`. Trois contrôles indépendants de la chaîne CSV → base → visualiseur.

## 1. Stats.xlsx (copies des CSV 2010-2023 faites par Samuel)

Toutes les cellules, additionnées par établissement et par cellule des deux côtés.

| Exercice | Cellules | Identiques | Ambiguës dans la base | Écarts |
|---|---:|---:|---:|---:|
| 2010-2011 | 40 938 | 40 938 | 0 | 0 |
| 2011-2012 | 34 595 | 34 494 | 101 | 0 |
| 2012-2013 | 32 731 | 32 637 | 94 | 0 |
| 2013-2014 | 25 261 | 25 261 | 0 | 0 |
| 2014-2015 | 26 605 | 26 605 | 0 | 0 |
| 2015-2016 | 29 888 | 29 888 | 0 | 0 |
| 2016-2017 | 29 568 | 29 568 | 0 | 0 |
| 2017-2018 | 28 396 | 28 396 | 0 | 0 |
| 2018-2019 | 24 777 | 24 777 | 0 | 0 |
| 2019-2020 | 26 117 | 26 117 | 0 | 0 |
| 2020-2021 | 23 869 | 23 869 | 0 | 0 |
| 2021-2022 | 24 519 | 24 517 | 0 | 2 |
| 2022-2023 | 23 987 | 23 987 | 0 | 0 |

- Écart : 2021-2022, établissement 11045317, page 17, ligne 2, colonne 9 : Stats.xlsx = 601, CSV = 4808.
- Écart : 2021-2022, établissement 11045317, page 17, ligne 3, colonne 9 : Stats.xlsx = 521, CSV = 3304.

Les deux écarts sont des corrections faites à la main dans Stats.xlsx : le total des délais moyen et médian avait été additionné (4 808 = somme des 8 groupes d'âge). Ces cellules font partie des totaux corrigés de la section 3 (601 y devient 701,94, la moyenne pondérée).

Les cellules ambiguës de 2011-2012 et 2012-2013 sont sur la page 1 (plusieurs installations sur la même ligne).

## 2. Rapports PDF remplis

Chaque cellule lue dans le PDF d'un établissement est comparée à la même cellule de la base, avant les corrections ponctuelles de la section 3. Une case vide du PDF vaut 0. 2022-2023 est lu par OCR (PDF numérisés) : les cellules non lues ne sont pas comptées, seules les valeurs lues sont comparées.

| Exercice | PDF | Identiques | Arrondi d'affichage | Écarts de valeur | Base seulement | PDF seulement |
|---|---:|---:|---:|---:|---:|---:|
| 2014-2015 | 24 | 26 228 | 1 370 | 0 | 126 | 23 |
| 2020-2021 | 19 | 23 378 | 0 | 0 | 0 | 0 |
| 2021-2022 | 19 | 24 115 | 0 | 0 | 0 | 0 |
| 2022-2023 | 19 | 17 709 | 0 | 64 | 1 409 | 243 |
| 2023-2024 | 19 | 24 483 | 800 | 0 | 232 | 11 |
| 2024-2025 | 19 | 24 015 | 636 | 0 | 255 | 23 |

- **Arrondi d'affichage** : le PDF affiche 1 décimale (ou un entier) et le CSV 2 décimales, ou l'inverse (en 2014-2015, le CSV arrondit les moyennes à l'entier).
- **Écarts de valeur 2022-2023** : lecture OCR ; 59 des 64 sont sur la page 17, où des lignes ont été mal attribuées par l'OCR. Ils ne sont pas vérifiés un par un ; aucun écart de ce type n'existe dans les exercices lus en texte.
- **Base seulement / PDF seulement** : surtout des cellules que le lecteur de PDF ne trouve pas (ligne de total au bas d'une page, liste d'installations des pages 1 et 2).
- **2014-2015** : les pages de détail 5A, 5B, 6A, 6B, 13A et 13B, absentes du CSV publié (seuls les sommaires 5T, 6T et 13T y sont), sont reprises des PDF (`recuperer_2014_2015.py`) ; pour chaque établissement, ligne et colonne, A + B = T publié (2 713 cellules, aucun écart).
- **2023-2024** : les pages 9, 11, 13, 13-1, 13-2, 14 et 15 du CSV sont reprises des PDF (`recuperer_2023_2024.py`) ; la comparaison porte donc sur les autres pages.
- Détail cellule par cellule : `validation/ecarts_pdf.csv` (2 386 lignes).

## 3. Totaux de délais additionnés (corrigés)

Lignes de délai moyen ou médian dont la colonne « Total » dépasse toutes les colonnes d'âge, ce qui est impossible pour une moyenne ou une médiane d'ensemble : le total publié est la somme des groupes (CSV et PDF concordent). `corriger_totaux.py` les remplace dans `corrections/valeurs.csv` : délai moyen = moyenne pondérée par le nombre de personnes (le calcul observé dans environ 90 % des totaux corrects) ; délai médian = médiane des médianes des groupes (approximation : la vraie médiane ne peut pas être recalculée). La valeur publiée reste dans la note de chaque cellule et dans la table `valeurs`.

| Exercice | Établissement | Page | Lignes | Cellules |
|---|---|---|---|---:|
| 2015-2016 | CR de la Gaspésie | 20 | 21 | 1 |
| 2017-2018 | Centre du Florès | 18 | 6 | 1 |
| 2019-2020 | CISSS de la Montérégie-Ouest | 17 | 6 | 1 |
| 2020-2021 | CISSS de la Montérégie-Ouest | 17 | 2, 3, 5, 6, 8, 9 | 6 |
| 2020-2021 | CISSS de la Montérégie-Ouest | 18 | 2, 3, 5, 6, 8, 9, 11, 12, 14, 15 | 10 |
| 2020-2021 | CISSS de la Montérégie-Ouest | 19 | 2, 3, 5, 6, 8, 9, 11, 12, 14, 15 | 10 |
| 2020-2021 | CISSS de la Montérégie-Ouest | 20 | 17, 18, 20, 21, 23, 24 | 6 |
| 2021-2022 | CISSS de la Montérégie-Ouest | 17 | 2, 3, 5, 6, 8, 9 | 6 |
| 2021-2022 | CISSS de la Montérégie-Ouest | 18 | 2, 3, 5, 6, 8, 9, 11, 12, 14, 15 | 10 |
| 2021-2022 | CISSS de la Montérégie-Ouest | 19 | 2, 3, 5, 6, 8, 9, 11, 12, 14, 15 | 10 |
| 2021-2022 | CISSS de la Montérégie-Ouest | 20 | 17, 18, 20, 21, 23, 24 | 6 |
| 2022-2023 | CIUSSS de la Capitale-Nationale | 17 | 2, 3 | 2 |
| 2022-2023 | CIUSSS du Saguenay – Lac-Saint-Jean | 18 | 8 | 1 |
| 2024-2025 | CISSS de Laval | 17 | 2 | 1 |
| 2024-2025 | CISSS de Laval | 18 | 14 | 1 |
| 2024-2025 | CIUSSS du Centre-Ouest-de-l'Île-de-Montréal | 19 | 5, 8, 15 | 3 |

Liste complète : `validation/aberrations.csv` (75 cellules).
