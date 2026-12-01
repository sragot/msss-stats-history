# Rapport de contrôle : base AS-485

Produit par `explorer/build_db.py` (base : `as485.sqlite`). Ne pas modifier à la main : relancer le script.

## Par exercice

| Exercice | Format | Lignes | Établ. | Cellules distinctes | Cellules en double | Zéros | Lignes avec installation | Pages |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2010-2011 | ancien | 40 938 | 27 | 40 938 | 0 | 14 644 | 0 | 28 |
| 2011-2012 | ancien | 34 696 | 24 | 34 595 | 101 | 11 471 | 0 | 27 |
| 2012-2013 | ancien | 32 825 | 24 | 32 731 | 94 | 11 427 | 0 | 27 |
| 2013-2014 | ancien | 25 261 | 24 | 25 261 | 0 | 6 529 | 0 | 25 |
| 2014-2015 | ancien | 26 605 | 24 | 26 605 | 0 | 8 204 | 0 | 25 |
| 2015-2016 | ancien | 29 888 | 24 | 29 888 | 0 | 7 869 | 0 | 30 |
| 2016-2017 | ancien | 29 568 | 23 | 29 568 | 0 | 8 389 | 0 | 28 |
| 2017-2018 | ancien | 28 396 | 23 | 28 396 | 0 | 6 995 | 0 | 28 |
| 2018-2019 | nouveau | 24 777 | 19 | 24 777 | 0 | 5 657 | 637 | 29 |
| 2019-2020 | nouveau | 26 117 | 19 | 26 117 | 0 | 7 260 | 355 | 26 |
| 2020-2021 | nouveau | 23 869 | 19 | 23 869 | 0 | 5 548 | 396 | 26 |
| 2021-2022 | nouveau | 24 519 | 19 | 24 519 | 0 | 6 048 | 0 | 24 |
| 2022-2023 | nouveau | 23 987 | 19 | 23 987 | 0 | 5 088 | 290 | 24 |
| 2023-2024 | nouveau | 37 513 | 19 | 19 636 | 6 289 | 237 | 177 | 19 |
| 2024-2025 | nouveau | 13 502 | 19 | 13 502 | 0 | 0 | 181 | 19 |

Lecture : *Cellules en double* = même établissement, installation, page, ligne et colonne plus d'une fois dans le fichier. Elles sont gardées toutes dans `valeurs` (colonne `rang`), mais la vue `cellules` les marque `ambigu = 1` avec une valeur vide.

## Anomalies repérées

- **2011-2012** : 101 cellules en double (pages 1), sans numéro d'installation pour les distinguer.
- **2012-2013** : 94 cellules en double (pages 1), sans numéro d'installation pour les distinguer.
- **2023-2024** : 6 289 cellules en double (pages 9, 11, 13, 13-1, 13-2, 14, 15), sans numéro d'installation pour les distinguer.
- **2024-2025** : aucune valeur à 0 : les zéros ne sont pas publiés, une cellule absente vaut 0.

En 2011-2012 et 2012-2013, les doublons sont sur la page 1 (liste des installations : plusieurs installations sur la même ligne).

En 2023-2024, le CSV publié a perdu les numéros de ligne de certaines sections. Exemple, CISSS du Bas-Saint-Laurent, page 9, colonne 1 : le CSV donne trois valeurs pour la ligne 1 (78, 85, 153), alors que le PDF rempli les place aux lignes 11 (TSA), 4 (DI) et 1 (DITSA). En fait, chaque ligne d'un groupe reçoit les valeurs de toutes les lignes du groupe, et les pages 14 et 15 sont croisées entre elles. Ces pages (9, 11, 13, 13-1, 13-2, 14, 15) sont reprises des PDF remplis par `recuperer_2023_2024.py` (fichier `corrections/2023-2024_pdf.csv`, table `corrections`) : pour chaque établissement et colonne, les valeurs lues dans le PDF sont exactement celles du CSV, seule leur ligne change.

En 2014-2015, le CSV publié ne contient que les sommaires 5T, 6T et 13T ; les pages de détail 5A, 5B, 6A, 6B, 13A et 13B (DI et TSA) sont reprises des PDF remplis par `recuperer_2014_2015.py` (fichier `corrections/2014-2015_pdf.csv`). Pour chaque établissement, ligne et colonne, A + B égale le sommaire publié.

## Pages présentes par exercice

| Exercice | Pages |
|---|---|
| 2010-2011 | 1A, 1B, 2, 3, 4A, 4B, 4T, 5A, 5B, 5T, 6T, 7A, 7B, 7T, 10, 11, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28 |
| 2011-2012 | 1, 2, 3, 4A, 4B, 4T, 5A, 5B, 5T, 6, 7A, 7B, 7T, 10, 11, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28 |
| 2012-2013 | 1, 2, 3, 4A, 4B, 4T, 5A, 5B, 5T, 6, 7A, 7B, 7T, 10, 11, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28 |
| 2013-2014 | 1, 2, 3, 4T, 5T, 6T, 7, 8, 9, 10, 11, 12, 13T, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 |
| 2014-2015 | 1, 2, 3, 4T, 5T, 6T, 7, 8, 9, 10, 11, 12, 13T, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 |
| 2015-2016 | 1, 2, 3, 4, 4-1, 5, 5-1, 5-2, 6, 6-1, 6-2, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25 |
| 2016-2017 | 1, 2, 4, 4-1, 5, 5-1, 5-2, 6, 6-1, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25 |
| 2017-2018 | 1, 2, 4, 4-1, 5, 5-1, 5-2, 6, 6-1, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25 |
| 2018-2019 | 1, 2, 4, 4-1, 5, 5-1, 5-2, 6, 6-1, 6-2, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25 |
| 2019-2020 | 1, 2, 4, 4-1, 5, 5-1, 5-2, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25 |
| 2020-2021 | 1, 2, 4, 4-1, 5, 5-1, 5-2, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25 |
| 2021-2022 | 1, 2, 4, 4-1, 5, 5-1, 5-2, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23 |
| 2022-2023 | 1, 2, 4, 4-1, 5, 5-1, 5-2, 7, 8, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 20, 23 |
| 2023-2024 | 1, 2, 5, 5-1, 5-2, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 23 |
| 2024-2025 | 1, 2, 5, 5-1, 5-2, 9, 10, 11, 12, 13, 13-1, 13-2, 14, 15, 16, 17, 18, 19, 23 |

## Établissements et lien vers les CISSS/CIUSSS

Noms de référence tirés de l'onglet Tech data de `AS485/Stats.xlsx` quand le numéro y figure. Le successeur est établi par région (RSS). Montréal (RSS 6) est partagée entre trois CIUSSS : on y compare au niveau régional, comme dans Stats.xlsx (« All Of Montreal »).

| RSS | No | Nom | Type | Années | Successeur | Lien |
|---:|---|---|---|---|---|---|
| 1 | 11044054 | CRDITED du Bas-St-Laurent | Avant la réforme | 2010-2011 → 2017-2018 | 11045119 (CISSS du Bas-St-Laurent) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 1 | 11045119 | CISSS du Bas-Saint-Laurent | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 2 | 11043585 | CRDITED du Saguenay–Lac-St-Jean | Avant la réforme | 2010-2011 → 2017-2018 | 11045127 (CIUSSS du Saguenay–Lac-St-Jean) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 2 | 11045127 | CIUSSS du Saguenay – Lac-Saint-Jean | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 3 | 11043908 | CRDI de Québec | Avant la réforme | 2010-2011 → 2017-2018 | 11045135 (CIUSSS de la Capitale-Nationale) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 3 | 11044336 | CSSS de Charlevoix | Avant la réforme | 2010-2011 → 2017-2018 | 11045135 (CIUSSS de la Capitale-Nationale) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 3 | 11045135 | CIUSSS de la Capitale-Nationale | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 4 | 11045143 | CIUSSS de la Mauricie-et-du-Centre-du-Québec | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 4 | 12526240 | CRDITED Mauricie et Centre-du-Québec | Avant la réforme | 2010-2011 → 2017-2018 | 11045143 (CIUSSS de la Mauricie-et-du-Centre-du-Québec) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 5 | 11045150 | CIUSSS de l'Estrie – CHUS | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 5 | 12536637 | CRDITED de l'Estrie (CENTRE D'ACCUEIL DIXVILLE INC.) | Avant la réforme | 2010-2011 → 2017-2018 | 11045150 (CIUSSS de l'Estrie - CHUS) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 5 | 12549952 | CR Estrie Inc. | Avant la réforme | 2010-2011 → 2017-2018 | 11045150 (CIUSSS de l'Estrie - CHUS) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 5 | 12566345 | CENTRE NOTRE-DAME DE L'ENFANT (SHERBROOKE) INC. | Avant la réforme | 2010-2011 → 2010-2011 | 11045150 (CIUSSS de l'Estrie - CHUS) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 6 | 11044922 | CRDITED de Montréal | Avant la réforme | 2011-2012 → 2017-2018 |  | région partagée entre 3 CISSS/CIUSSS : comparaison régionale seulement |
| 6 | 11045168 | CIUSSS de l'Ouest-de-l'Île-de-Montréal | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 6 | 11045176 | CIUSSS du Centre-Ouest-de-l'Île-de-Montréal | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 6 | 11045184 | CIUSSS du Centre-Sud-de-l'Île-de-Montréal | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 6 | 12114922 | Atelier le fil d'Ariane Inc. | Autre établissement | 2010-2011 → 2024-2025 |  | toujours actif |
| 6 | 12582292 | Centre Miriam | Avant la réforme | 2010-2011 → 2017-2018 |  | région partagée entre 3 CISSS/CIUSSS : comparaison régionale seulement |
| 6 | 13005756 | CENTRE DE READAPTATION LISETTE-DUPRAS | Avant la réforme | 2010-2011 → 2010-2011 |  | région partagée entre 3 CISSS/CIUSSS : comparaison régionale seulement |
| 6 | 13080791 | CR de l'Ouest de Montréal | Avant la réforme | 2010-2011 → 2017-2018 |  | région partagée entre 3 CISSS/CIUSSS : comparaison régionale seulement |
| 6 | 21491683 | SERVICES DE READAPTATION L'INTEGRALE | Avant la réforme | 2010-2011 → 2010-2011 |  | région partagée entre 3 CISSS/CIUSSS : comparaison régionale seulement |
| 6 | 21491691 | CR EN DEFICIENCE INTELLECTUELLE GABRIELLE-MAJOR | Avant la réforme | 2010-2011 → 2010-2011 |  | région partagée entre 3 CISSS/CIUSSS : comparaison régionale seulement |
| 7 | 11045218 | CISSS de l'Outaouais | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 7 | 12788907 | Pavillon du Parc | Avant la réforme | 2010-2011 → 2017-2018 | 11045218 (CISSS de l'Outaouais) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 8 | 11045226 | CISSS de l'Abitibi-Témiscamingue | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 8 | 12469490 | Clair Foyer Inc. | Avant la réforme | 2010-2011 → 2017-2018 | 11045226 (CISSS de l'Abitibi-Témiscamingue) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 8 | 12777694 | Centre de réadaptation La Maison | Avant la réforme | 2010-2011 → 2017-2018 | 11045226 (CISSS de l'Abitibi-Témiscamingue) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 9 | 11042819 | CPR de la Côte-Nord | Avant la réforme | 2010-2011 → 2017-2018 | 11045234 (CISSS de la Côte-Nord) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 9 | 11045234 | CISSS de la Côte-Nord | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 11 | 11044088 | CISSS des Îles | CISSS/CIUSSS | 2010-2011 → 2024-2025 |  | toujours actif |
| 11 | 11045242 | CISSS de la Gaspésie | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 11 | 29732203 | CR de la Gaspésie | Avant la réforme | 2010-2011 → 2017-2018 | 11045242 (CISSS de la Gaspésie) | par région (Gaspésie ; les Îles gardent leur propre numéro) |
| 12 | 11043742 | CRDITED Chaudière-Appalaches | Avant la réforme | 2010-2011 → 2017-2018 | 11045333 (CISSS de Chaudière-Appalaches) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 12 | 11045333 | CISSS de Chaudière-Appalaches | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 13 | 11045267 | CISSS de Laval | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 13 | 21491667 | CRDITED de Laval | Avant la réforme | 2010-2011 → 2017-2018 | 11045267 (CISSS de Laval) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 14 | 11042579 | CR La Myriade | Avant la réforme | 2010-2011 → 2017-2018 | 11045275 (CISSS de Lanaudière) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 14 | 11045275 | CISSS de Lanaudière | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 15 | 11045283 | CISSS des Laurentides | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
| 15 | 12979662 | Pavillon Ste-Marie | Avant la réforme | 2010-2011 → 2015-2016 | 11045283 (CISSS des Laurentides) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 15 | 21491725 | Centre du Florès | Avant la réforme | 2010-2011 → 2017-2018 | 11045283 (CISSS des Laurentides) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 16 | 11042983 | CRDITED de la Montérégie-Est | Avant la réforme | 2010-2011 → 2017-2018 | 11045317 (CISSS de la Montérégie-Ouest) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 16 | 11043205 | Réadaptation du Sud-Ouest et du Renfort | Avant la réforme | 2010-2011 → 2017-2018 | 11045317 (CISSS de la Montérégie-Ouest) | par région (un seul CISSS/CIUSSS déclarant dans la RSS) |
| 16 | 11045317 | CISSS de la Montérégie-Ouest | CISSS/CIUSSS | 2018-2019 → 2024-2025 |  | toujours actif |
