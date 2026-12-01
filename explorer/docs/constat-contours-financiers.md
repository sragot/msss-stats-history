# CONSTAT — Structure des fichiers xlsx des Contours financiers du MSSS (2013-2014 à 2024-2025)

**Objectif** : constat en lecture seule de la structure des xlsx des Contours financiers, pour préparer l'ingestion de la famille « dépenses par programmes ».
**Périmètre retenu** (décision `evaluation.md` §8) : la famille 1 du plan = les dépenses par programmes des Contours financiers (dossier `Contours financiers/` + les 3 xlsx de Samuel, hors Git). Pas de niveau établissement attendu dans les Contours (région / centre d'activités seulement) ; dollars courants partout dans les sources brutes.
**Méthode** : les xlsx n'ont pas été ouverts ; seules les descriptions textuelles préparées dans `_inventaire/` ont été utilisées (un fichier par exercice, plus les trois xlsx de Samuel et `evaluation.md`). Règle suivie : ce qui n'est pas dans les inventaires est marqué **« à vérifier »**. Aucun fichier source n'a été modifié ni copié.
**Licences** : transformation sous CC BY 4.0 (© Samuel Ragot, `LICENCE-DONNEES.md`) ; code sous MIT (`LICENSE`).

---

## 1. Les quatre vues par exercice

Chaque exercice 2015-2016 à 2024-2025 publie **4 xlsx** (les 4 vues) ; 2013-2014 et 2014-2015 publient en plus les « matrices méthodologiques » (xlsx + doc). Noms de fichiers très hétérogènes (casse, tirets, `(1)`, `(2)`, préfixes `01-`…`07-` en 2014-2015).

### 1.0 Inventaire des fichiers par exercice

| Exercice | Vue A (SAD × CA × région) | Vue B (SAD × programme × région) | Vue C (programme × CA) | Vue D (programme × région) | Autres fichiers |
|---|---|---|---|---|---|
| 2013-2014 | `SAD-par-Ca-201314.xlsx` | `Depenses-de-services-a-domicile-par-programme-et-par-region-2013-2014.xlsx` | `Depenses-par-programme-et-par-centre-dactivites-2013-2014(2).xlsx` | `Depenses-par-programme-et-par-region-2013-2014(1).xlsx` | `Matrice-methodologique-Resultats-2013-2014.xlsx` (3 feuilles : `Description des colonnes` 10×2, `Abréviation programme` 15×2, `Matrice 1314` 416×13) + `Matrice-methodologique-Documentation-2013-2014.doc` |
| 2014-2015 | `01-Contour-Financier-SAD-par-CA-2014-15.xlsx` | `06-Contour-Financier-SAD-par-prog-et-region-2014-15.xlsx` | `03-Contour-Financier-Depenses-prog-par-CA-2014-15(1).xlsx` | `04-Contour-Financier-Depenses-prog-Regions-2014-15.xlsx` | `05-…Matrice-methodologique-2014-15.doc`, `07-…Matrice-methodologique-Contour-2014-15.xlsx` (`Matrice 1415` 415×13) |
| 2015-2016 | `Depenses_de_services_a_domicile_par_centre_d-activites_et_par_region_1516.xlsx` | `Depenses_de_services_a_domicile_par_programme_et_par_region_1516.xlsx` | `Depenses_par_programme_et_par_centre_d-activites_1516(1).xlsx` | `Depenses_par_programme_et_par_regions_1516.xlsx` | — |
| 2016-2017 | `depenses-de-services-a-domicile-par-CA-et-par-region-1617.xlsx` | `depenses-de-services-a-domicile-par-programme-et-par-region-1617.xlsx` | `depenses-par-programme-et-par-centre-dactvites-1617(1).xlsx` | `depenses-par-programme-et-par-region-1617.xlsx` | — |
| 2017-2018 | `depenses-de-services-a-domicile-par-CA-et-par-region-1718.xlsx` | `…-par-programme-et-par-region-1718.xlsx` | `depenses-par-programme-et-par-centre-dactivites-1718(1).xlsx` | `depenses-par-programme-et-par-region-1718.xlsx` | — |
| 2018-2019 | `…-1819.xlsx` | `…-1819.xlsx` | `…-1819(1).xlsx` | `…-1819.xlsx` | — |
| 2019-2020 | `…-1920.xlsx` | `…-1920.xlsx` | `…-1920.xlsx` | `…-1920.xlsx` | — |
| 2020-2021 | `…-2021.xlsx` | `…-2021.xlsx` | `…-2021.xlsx` | `…-2021.xlsx` | — |
| 2021-2022 | `…-2022.xlsx` | `…-2022.xlsx` | `…-2022.xlsx` | `…-2022.xlsx` | — |
| 2022-2023 | `depenses-services-a-domicile-par-ca-et-region-2023(2).xlsx` | `depenses-services-a-domicile-par-programme-et-par-region-2023(1).xlsx` | `depenses-programme-et-centre-activites_22-23.xlsx` | `depenses-programme-et-region_22-23.xlsx` | — |
| 2023-2024 | `depenses-services-a-domicile-par-ca-et-region-2324.xlsx` | `depenses-services-a-domicile-par-programme-et-par-region-2324.xlsx` | `depenses_par_programme_et_par_centre_activites_2324.xlsx` | `depenses_par_programme_et_par_region_2324.xlsx` | — |
| 2024-2025 | `depenses-services-a-domicile-par-ca-et-region-2425.xlsx` | `depenses-services-a-domicile-par-programme-et-par-region-2425.xlsx` (2 feuilles) | `depenses_par_programme_et_par_centre_activites_2425.xlsx` (2 feuilles) | `depenses_par_programme_et_par_region_2425.xlsx` (2 feuilles, dont `Info BD`) | — |

### Vue A — SAD par centre d'activités (CA) × région

| Exercice | Fichier | Feuille | Dim. | Forme constatée |
|---|---|---|---|---|
| 2013-2014 | `SAD-par-Ca-201314.xlsx` | `SAD par ca 1314` | 26×23 | 18 RSS + `TOTAL QUÉBEC` en lignes ; ~11 services SAD en colonnes, chacun avec son code c/a (6170, 6530, 6530, 6561, 7080, 7111, 7120, 7161, 7162, 7163, 6351) ; titre « SERVICES À DOMICILE : LES COÛTS DIRECTS NETS », mention « Excluant les coûts additionnels relatifs à la… » ; $ avec centimes ; 0 formule, 0 fusion |
| 2014-2015 | `01-Contour-Financier-SAD-par-CA-2014-15.xlsx` | `SAD par ca 1415` | 27×22 | Idem + colonne c/a 6864 ; « VERSION FINALE / DOCUMENT DE TRAVAIL » ; 0 formule |
| 2015-2016 | `Depenses_de_services_a_domicile_par_centre_d-activites_et_par_region_1516.xlsx` | `SAD par ca` | 28×24 | Idem ; centimes ; 0 formule |
| 2016-2017 | `depenses-de-services-a-domicile-par-CA-et-par-region-1617.xlsx` | `Dépenses SAD par ca région 1617` | 27×24 | Idem mais **valeurs entières** (arrondies) ; 0 formule |
| 2017-2018 | `…-1718.xlsx` | `…1718` | 26×24 | Idem, centimes à nouveau ; 0 formule |
| 2018-2019 | `…-1819.xlsx` | `…1819` | 26×26 | Idem, entiers ; 0 formule |
| 2019-2020 | `…-1920.xlsx` | `…1920` | 27×22 | Inhalothérapie (c/a 6351) réapparaît ; entiers ; 0 formule |
| 2020-2021 | `…-2021.xlsx` | `…2021` | 27×24 | Idem ; 0 formule |
| 2021-2022 | `…-2022.xlsx` | `…2122` | 27×24 | Idem ; 0 formule |
| 2022-2023 | `depenses-services-a-domicile-par-ca-et-region-2023(2).xlsx` | `…2223` | 27×24 | Idem ; 0 formule |
| 2023-2024 | `depenses-services-a-domicile-par-ca-et-region-2324.xlsx` | `Dépenses SAD par région 2324` | 25×25 | 11 mesures incl. Inhalothérapie ; **56 formules** (cache présent) ; 0 fusion |
| 2024-2025 | `depenses-services-a-domicile-par-ca-et-region-2425.xlsx` | `Dépenses SAD par région 2425` | 42×61 | **Rupture de forme** : « Version finalé, univers CA révisé 2024-2025 » ; blocs `Santé Québec` / `Établissements privés (AS-425)` / `Établissements nordiques (AS-425)` / `Total …` / `Total Québec` en lignes ; en-têtes hiérarchiques « Tableau 1 - Soutien à domicile (SAD) » avec codes 4020, 6173, 6351, 6531, 6561, 7111, 7161, 7162, 7163, 6174 ; nouvelles mesures (services de soins spirituels, soins infirmiers réguliers/continus, SAD_équipement…) ; **302 formules, 23 fusions** ; notes 1–3 en pied |

### Vue B — SAD par programme × région

| Exercice | Fichier | Feuille | Dim. | Forme constatée |
|---|---|---|---|---|
| 2013-2014 | `Depenses-de-services-a-domicile-par-programme-et-par-region-2013-2014.xlsx` | `Dépenses par prog 1314` | 233×8 | **Blocs en lignes** par programme (8 libellés en colonne 1 : `SERVICES GÉNÉRAUX`, `DÉFICIENCE PHYSIQUE`, `DÉFICIENCE INTELLECTUELLE ET TSA`, `SOUTIEN À L'AUTONOMIE DES PA`, `SANTÉ MENTALE`, `SANTÉ PHYSIQUE`, `SANTÉ PUBLIQUE`, `ENSEMBLE DES CLIENTÈLES`), chacun = 18 RSS + `TOTAL ` ; 5 mesures en colonnes : `SOUS-TOTAL SERVICES`, `ACTIVITÉS DE SOUTIEN`, `TOTAL SERVICES ET SOUTIEN`, `Organismes communautaires`, `GRAND TOTAL` ; cellule d'en-tête `DGCFIB` + date (2015-03-19) ; $ avec centimes ; 0 formule, 0 fusion |
| 2014-2015 | `06-Contour-Financier-SAD-par-prog-et-region-2014-15.xlsx` | `Dépenses par prog 1415` | 236×7 | Même forme ; `DGFIB` + date (2016-03-24) ; **393 formules** (cache présent) |
| 2015-2016 | `Depenses_de_services_a_domicile_par_programme_et_par_region_1516.xlsx` | `Dépenses par prog` | 236×7 | Même forme ; `DGFIB` + date (2017-03-14) ; **393 formules** (cache présent) |
| 2016-2017 | `depenses-de-services-a-domicile-par-programme-et-par-region-1617.xlsx` | `Dépenses SAD par prog 1617` | 28×10 | **Rupture de forme** : 7 programmes **en colonnes** (`Services généraux`, `Santé physique`, `Santé mentale`, `Santé publique`, `Soutien à l'autonomie des PA`, `Déficience intellectuelle et TSA`, `Déficience physique`) + `GRAND TOTAL` ; lignes = 18 RSS + `TOTAL QUÉBEC` + `Pourcentage` + `TOTAL régions 10, 17 et18` + `TOTAL moins régions 10, 17 et18` ; `Santé publique` = 0 partout ; titre « SERVICES À DOMICILE PAR PROGRAMME 2016-2017 » ; centimes ; 0 formule |
| 2017-2018 … 2021-2022 | un fichier `…-1718` / `…-1819` / `…-1920` / `…-2021` / `…-2022.xlsx` | `Dépenses SAD par prog/région …` | 28×10 | Même forme que 2016-2017 ; 2021-2022 : **138 formules**, `Santé publique` vide (et 0 ailleurs) |
| 2022-2023 | `depenses-services-a-domicile-par-programme-et-par-region-2023(1).xlsx` | `Dépenses SAD par région 2223` | 28×10 | Même forme + ligne « Incluant les activités de soutien » ; 0 formule |
| 2023-2024 | `depenses-services-a-domicile-par-programme-et-par-region-2324.xlsx` | `Dépenses SAD par région 2324` | 28×10 | Même forme ; **50 formules** |
| 2024-2025 | `depenses-services-a-domicile-par-programme-et-par-region-2425.xlsx` | `Dépenses SAD par région 2425` + `Syntése 2_2425` | 26×10 ; 26×18 | Feuille 1 : RSS 01–16 + `TOTAL  Santé Québec` + `Pourcentage` + `TOTAL régions 10, 17 et 18` + `Ensemble Québec` ; en-têtes `Santé Québec` / `DAPF` ; **41 formules**. Feuille 2 (`Syntése`) : mêmes 7 programmes + `SOUS-TOTAL` + bloc `ORGANISMES COMMUNAUTAIRES SAD` (Perte d'autonomie, DI et TSA…) ; **86 formules, 1 fusion** |

### Vue C — Dépenses par programme × centre d'activités

| Exercice | Fichier | Feuille | Dim. | Forme constatée |
|---|---|---|---|---|
| 2013-2014 | `Depenses-par-programme-et-par-centre-dactivites-2013-2014(2).xlsx` | `Par centre d'activités` | 298×16 | Lignes = code C/A + `NOM C/A` (4112…5537, 289 codes distincts, vérifiés dans le fichier) + 1ère ligne `Crédits des organismes communautaires` ; colonnes = 11 programmes (`Services généraux`, `Santé physique`, `Santé mentale`, `Santé publique`, `Soutien à l'autonomie des PA`, `Déficience intellectuelle et TSA`, `Déficience physique`, `Dépendances`, `Jeunes en difficultés`, `Administration`, …) ; titre `DÉPENSES PAR PROGRAMME, PAR CENTRE D'ACTIVITÉ`, `VERSION FINALE` ; **13 formules** (cache présent) ; 3 notes « N. B. … » en pied ; $ avec centimes |
| 2014-2015 | `03-Contour-Financier-Depenses-prog-par-CA-2014-15(1).xlsx` | `Par centre d'activités` | 299×16 | Idem ; 13 formules |
| 2015-2016 | `Depenses_par_programme_et_par_centre_d-activites_1516(1).xlsx` | `Par centre d'activités` | 318×16 | Idem ; 13 formules |
| 2016-2017 | `depenses-par-programme-et-par-centre-dactvites-1617(1).xlsx` | `Dépenses par Ca et prog 1617` | 312×16 | Idem ; 13 formules |
| 2017-2018 | `…-1718(1).xlsx` | `…1718` | 314×16 | Idem ; 13 formules |
| 2018-2019 | `…-1819(1).xlsx` | `…1819` | 312×15 | Idem ; 13 formules |
| 2019-2020 | `…-1920.xlsx` | `Par centre d'activités` | 316×15 | Idem ; 13 formules |
| 2020-2021 | `…-2021.xlsx` | `Par centre d'activités` | 320×15 | Idem ; 13 formules |
| 2021-2022 | `…-2022.xlsx` | `Par centre d'activités` | 319×15 | Idem mais **libellés de C/A raccourcis** (ex. `Dev, adapt.,int.soc.-enfant0-5ans`, `RI-DI et TSA`) ; 0 formule |
| 2022-2023 | `depenses-programme-et-centre-activites_22-23.xlsx` | `Par centre d'activités` | 325×17 | Idem + ligne `Total` en pied avec totaux par programme ; 13 formules |
| 2023-2024 | `depenses_par_programme_et_par_centre_activites_2324.xlsx` | `Depenses_par_prog_et_par_CA` | 372×17 | Idem ; 0 formule ; note « Donnée absente au 16 décembre 2024 » en pied |
| 2024-2025 | `depenses_par_programme_et_par_centre_activites_2425.xlsx` | `Depenses_par_prog_et_par_CA` + `Par CA_SQ_MSSS 2425` | 421×17 ; 562×16 | Feuille 1 : idem + **nouveaux codes 4010, 4020, 4031–4035** (soins pédiatriques, soins spirituels…) ; 0 formule. Feuille 2 : ajoute une colonne `Rersponsabilité` (`Santé Québec` / `MSSS`), totaux `Total Santé Québec`, `Total régions nordiques`, `Total QUÉBEC ` ; 26 formules |

### Vue D — Dépenses par programme × région

| Exercice | Fichier | Feuille | Dim. | Forme constatée |
|---|---|---|---|---|
| 2013-2014 | `Depenses-par-programme-et-par-region-2013-2014(1).xlsx` | `Par région` | 38×28 | 18 RSS + `TOTAL QUÉBEC` + `Pourcentage` + 3 notes N. B. + `ANNÉE 2012-2013` en lignes ; colonnes = programme **+ colonne `%` intercalée** (28 col.) ; `VERSION FINALE`, `Excluant les coûts additionnels…` ; 0 formule, 0 fusion |
| 2014-2015 | `04-Contour-Financier-Depenses-prog-Regions-2014-15.xlsx` | `Par région` | 38×28 | Idem ; `RSS 16 Montérégie *` + note « * Les dépenses du CSSS La Pommeraie et du CSS… » (tronquée dans l'inventaire) ; 0 formule |
| 2015-2016 | `Depenses_par_programme_et_par_regions_1516.xlsx` | `Par région` | 37×27 | Idem + lignes « Incluant les organismes communautaires » et « Source : AS-471 pages 650, 700 et 701… » ; 0 formule |
| 2016-2017 | `depenses-par-programme-et-par-region-1617.xlsx` | `Dépenses par région prog 1617` | 26×27 | Colonnes programme + `%` (27 col.) ; 0 formule |
| 2017-2018 | `…-1718.xlsx` | `Dépenses par région prog 1718` | 27×15 | **% supprimés** : 11 programmes en colonnes (`…`, `Dépendances`, `Jeunes en difficulté`, `Administration`, `Soutien aux services`) + 18 RSS + `TOTAL QUÉBEC` ; 0 formule |
| 2018-2019, 2019-2020 | `…-1819.xlsx`, `…-1920.xlsx` | `…` | 26×14 | Idem ; 0 formule |
| 2020-2021 | `…-2021.xlsx` | `Dépenses par région prog 2021` | 27×14 | Idem + ligne `Pourcentage` ; 0 formule |
| 2021-2022 | `…-2022.xlsx` | `…2122` | 27×14 | Idem + notes N. B. en pied ; **31 formules** |
| 2022-2023 | `depenses-programme-et-region_22-23.xlsx` | `…2223` | 27×14 | Idem ; `TOTAL QUÉBEC (CDN)` ; noms de RSS légèrement différents (`Saguenay-Lac-Saint-Jean` sans double tiret) ; 0 formule |
| 2023-2024 | `depenses_par_programme_et_par_region_2324.xlsx` | `…2324` | 26×14 | Idem + `TOTAL QUÉBEC (CDN)` + note « Donnée absente au 16 décembre 2024 » ; **32 formules** |
| 2024-2025 | `depenses_par_programme_et_par_region_2425.xlsx` | `Dépenses par région prog. 2425` + `Info BD` | 35×14 ; 139×6 | Feuille principale : ajoute ` Santé Québec - Siège social`, `TOTAL Santé Québec (CDN)`, bloc `Établissements sous la gouverne de MSSS` (RSS 17, 18), `TOTAL régions nordiques (CDN)`, `TOTAL QUÉBEC (CDN)`, `Pourcentage` ; note « Les charges non réparties sont incluses » ; **78 formules, 0 fusion**. Feuille `Info BD` : composantes du contour 2024-2025 (AS-001, AS-425, AS-471), établissements par RSS (111/114) ; 2 formules, 2 fusions |

### 1.5 Ruptures de forme constatées

1. **2015-2016 → 2016-2017 (rupture majeure)** : vue B passe de blocs-programmes en lignes × 5 mesures à 7 programmes en colonnes × RSS en lignes (+ `GRAND TOTAL`, `Pourcentage`, lignes « TOTAL régions 10, 17 et 18 » / « TOTAL moins régions 10, 17 et 18 ») ; la forme change ; les **noms** des sept programmes sont identiques avant et après (constaté directement dans `…par-programme-et-par-region-2013-2014.xlsx` et `…1617.xlsx`) ; avant 2016-2017 s'ajoute le bloc `ENSEMBLE DES CLIENTÈLES` (voir §2.1). Même rupture constatée dans `Depenses_SAD.xlsx` de Samuel (feuilles 1617+). Décision `evaluation.md` §8 : les deux périodes sont affichées **séparément, sans relier les programmes**.
2. **2013-2015 vs après** : 2013-2014 et 2014-2015 incluent les matrices méthodologiques (xlsx `Matrice-methodologique-…` + doc) et des préfixes numérotés ; à partir de 2015-2016, exactement 4 xlsx par exercice. La vue D garde les colonnes `%` jusqu'en 2016-2017, puis les supprime à partir de 2017-2018.
3. **2024-2025** : univers CA révisé (vue A refondue en 42×61 avec blocs Santé Québec / privés / nordiques, 23 fusions) ; vues B et D ajoutent des lignes/feuilles « Santé Québec » et des totaux « (CDN) » ; vue C ajoute les codes 40xx et une feuille « par responsabilité ».
4. **Arrondis** : vue A en entiers dès 2016-2017 (centimes avant) ; `Depenses SAD22-23` de Samuel : `GRAND TOTAL` arrondi à l'entier.

---

## 2. Nomenclatures constatées

### 2.1 Programmes

- **Vue C/D (toutes périodes)** — 11 colonnes : `Services généraux`, `Santé physique`, `Santé mentale`, `Santé publique`, `Soutien à l'autonomie des PA`, `Déficience intellectuelle et TSA`, `Déficience physique`, `Dépendances`, `Jeunes en difficultés`, `Administration`, `Soutien aux services` (les 11 colonnes sont visibles de 2017-2018 dans la vue D ; en 2013-2016 la vue D fait 27–28 colonnes = programmes + `%`).
- **Matrice méthodologique** (`Abréviation programme`, 2013-2014 et 2014-2015) — 13 abréviations : `Admin`=Administration, `SS`=Soutien aux services, `GBÉ`=Gestion des bâtiments et des équipements, `DP`=Déficience physique, `DITSA`=DI et TSA, `Dép`=Dépendances, `JD`=Jeunes en difficulté, `SAPA`=Soutien à l'autonomie, `SG`=Services généraux, `SM`=Santé mentale, `SPH`=Santé physique, `SPUB`=Santé publique.
- **Vue B avant 2016-2017** — 8 blocs en lignes : `SERVICES GÉNÉRAUX`, `DÉFICIENCE PHYSIQUE`, `DÉFICIENCE INTELLECTUELLE ET TSA`, `SOUTIEN À L'AUTONOMIE DES PA`, `SANTÉ MENTALE`, `SANTÉ PHYSIQUE`, `SANTÉ PUBLIQUE`, `ENSEMBLE DES CLIENTÈLES`.
- **Vue B à partir de 2016-2017** — 7 programmes en colonnes : `Services généraux`, `Santé physique`, `Santé mentale`, `Santé publique`, `Soutien à l'autonomie des PA`, `Déficience intellectuelle et TSA`, `Déficience physique`. `Santé publique` = 0 (vide en 2021-2022).
- **Constat à la relecture (fichiers ouverts directement)** : les sept noms de programmes de la vue B sont **les mêmes** avant et après 2016-2017 (`Services généraux`, `Santé physique`, `Santé mentale`, `Santé publique`, `Soutien à l'autonomie des PA`, `Déficience intellectuelle et TSA`, `Déficience physique`) ; les vues C et D portent les mêmes 11 noms sur toute la période. Ce qui change en 2016-2017 est la **forme** (blocs en lignes → matrice) et le bloc `ENSEMBLE DES CLIENTÈLES` ; un changement de **contenu** (périmètre, répartition) sous les mêmes noms n'est ni constaté ni exclu : **à vérifier**. Décision en vigueur (`evaluation.md` §8) : périodes affichées séparément, sans table de correspondance ; à soumettre de nouveau à Samuel à la lumière de ce constat.

### 2.2 Sous-programmes / mesures

- Vue B avant 2016-2017 (5 mesures) : `SOUS-TOTAL SERVICES`, `ACTIVITÉS DE SOUTIEN`, `TOTAL SERVICES ET SOUTIEN`, `Organismes communautaires`, `GRAND TOTAL`.
- Vue A (services SAD, avec code c/a) : `Soins infirmiers à domicile` (6170), `Aide à domicile (CLSC)` (6530), `Aide à domicile (Allocations)` (6530), `Services psychosociaux à domicile` (6561), colonne c/a 6864 (libellé non visible dans l'extrait — à vérifier), `Soutien aux familles de personnes handicapées` (7080), `Nutrition à domicile` (7111), `Intervention communautaire` (7120), `Ergothérapie à domicile` (7161), `Physiothérapie à domicile` (7162), `Prêt d'équipement aux usagers…` (7163), `Inhalothérapie à domicile` (6351, présente en 2013-2014 et 2019-2020+, absente/masquée ailleurs — à vérifier). En 2024-2025 : codes 4020, 6173, 6351, 6531, 6561, 7111, 7161, 7162, 7163, 6174 et mesures renommées (ex. `Soins infirmiers à domicile réguliers`, `…continus`, `Aide à domicile régulière CLSC1`, `SAD_équipement`, `Services de soins spirituels à domicile`).
- Vue D : colonnes `%` = pourcentage (taux non additif), présentes 2013-2014…2016-2017 puis supprimées (sauf ligne `Pourcentage` en pied à certaines années).

### 2.3 Régions (RSS) — stables sur toute la période

`RSS 01  Bas-Saint-Laurent`, `02  Saguenay--Lac-Saint-Jean`, `03  Capitale-Nationale` (ou `Capitale Nationale`), `04  Mauricie et Centre-du-Québec`, `05  Estrie`, `06  Montréal`, `07  Outaouais`, `08  Abitibi-Témiscamingue`, `09  Côte-Nord`, `10  Nord-du-Québec`, `11  Gaspésie--Îles-de-la-Madeleine`, `12  Chaudière-Appalaches`, `13  Laval`, `14  Lanaudière`, `15  Laurentides`, `16  Montérégie` (parfois `Montérégie *` ou avec espace de fin), `17  Nunavik`, `18  Terres-Cries-de-la-Baie-James`. Totaux : `TOTAL QUÉBEC`, `TOTAL ` (vue B avant), `Ensemble Québec`, `TOTAL QUÉBEC (CDN)`, `TOTAL  Santé Québec` (2024-2025). Variantes d'orthographe constatées (double tiret, espaces) — à normaliser à l'ingestion.

### 2.4 Centres d'activités (codes) — vue C et matrice

Codes constatés en colonne 1 (2013-2014) : `4112, 4114, 4116, 4120, 4131, 4132, 4133, 4134, 4140, 4150, 4160, 5100, 5201, 5202, 5203, 5401, 5402, 5410, 5501, 5502, 5504, 5505, 5511, 5512, 5513, 5514, 5515, 5516, 5517, 5521, 5523, 5526, 5527, 5532, 5533, 5534, 5535, 5536, 5537` ; en 2022-2023 s'ajoute `5403` ; en 2024-2025 s'ajoutent `4010, 4020, 4031, 4032, 4033, 4034, 4035`. Matrice méthodologique : `8888` = `Organismes communautaires` (caractère « Non exclusif »). Les libellés de C/A sont **raccourcis à partir de 2021-2022** (ex. `Dev, adapt.,int.soc.-enfant0-5ans`, `Prévention ITSS`, `RI-DI et TSA`) — la liste exacte des codes/libellés par année est **à vérifier** au-delà des extraits.

### 2.5 Comparaison avec les trois xlsx de Samuel (hors Git)

- `Depenses_SAD.xlsx` (146 809 o, 11 feuilles) : reprend les mêmes feuilles que les vues A/B exercice par exercice (`Dépenses par prog 1314/1415/15-16`, `Dépenses SAD par prog 1617`, `… 1718`, `… par région 1819/1920/2021/2122 (2`, `Depenses SAD22-23`) + `Sommaire`. **Mêmes valeurs constatées sur les échantillons** (ex. RSS 01 2013-2014 Services généraux 4 176 268,61 ; RSS 01 2016-2017 Services généraux 6 668 953,11 — identiques aux fichiers MSSS) ; tableaux nommés (`Dépenses_par_prog_1314`…), en-tête `DGCFIB`/`DGFIB` avec codes 42082 / 42453 / 42808. Correspondance exhaustive des totaux : **à vérifier**. `Sommaire` (47×12) = « SERVICES À DOMICILE EN DI-TSA PAR RÉGION », RSS × exercices 2013-2014…2023-2024, la plupart des cellules en `ArrayFormula` **sans valeur en cache lisible** (RSS 01 en 2013-2014…2022-2023), valeur fixe pour 2023-2024.
- `historique.xlsx` (104 728 o, 7 feuilles) : `Historique des dépenses` (86×15) = 58 **codes budgétaires** (5516, 5526, 5536, 5546, 5556, 6120, 6140, 6173, 6178, 6370, 6390, 6430, 6531, 6542, 6552, 6561, 6564, 6565, 6602, 6800, 6805, 6865, 6870, 6880…) avec `Programme`, `Type 1` (Hébergement, Services, Médical, Sociopro, Familles, Admin, Transport, Subventions, Total), `Type 2` (RI, RTF, Soins infirmiers, Scolaire, SAD, Internat, RRAAC, Communautaire) × exercices 2013-2014…2023-2024 ; codes créés tardivement = cellules vides avant création (6120, 6140, 6390) ; 2023-2024 contient une valeur **négative** (−8 040,33) ; `Par grandes catégories` = 736 formules `SUMIF` + 22 fusions ; `Feuil1` (7×43 : 43 catégories × exercices 2013-2014…2017-2018 + ligne `Variation`, quelques `N/A`) ; `$ par capita DI-TSA` inclut `Inflation Canada %` (1,48 ; 0,97 ; 2,01 ; 2,13 ; 1,7 ; 1,44 ; 2,4 ; 1,02 ; 5,14 ; 5,92) ; `Nbr DI TSA` avec correspondance AS-485 (`P23L01C09`… à partir de 2013, `P04AL08C07`/`P04BL08C07` avant) ; `Graphiques` (8 graphiques) ; `Tech data` (listes de catégories).
- `historique_par_region.xlsx` (36 089 o, 3 feuilles) : `Budgets en DI-TSA` (25×14) = 18 RSS + `TOTAL QUÉBEC` × 2013-2014…2023-2024 + `Tx variation` (formule) ; **les valeurs constatées sont celles de la colonne `Déficience intellectuelle et TSA` de la vue D** (ex. RSS 01 2013-2014 = 31 940 548,6454836) ; notes tronquées en pied : « * Jusque 2014 Les dépenses du CSSS La Pommeraie et du CSSS d'… » (RSS 16) et « ** le chiffre est de 7,3% car il exclut les montants du dépi… » — **à vérifier en lisant la feuille**. `Tx natalité` (17 régions administratives + Québec, 2013…2017p, p = provisoire) ; `Feuil2` vide + 1 graphique.

---

## 3. Formules, fusions, exclusions, notes, unités

### 3.1 Formules par vue et par exercice

| Vue | 2013-2014 | 2014-2015 | 2015-2016 | 2016-2017 … 2020-2021 | 2021-2022 | 2022-2023 | 2023-2024 | 2024-2025 |
|---|---|---|---|---|---|---|---|---|
| A (SAD × CA) | 0 | 0 | 0 | 0 | 0 | 0 | 56 | 302 (+23 fusions) |
| B (SAD × prog) | 0 | 393 | 393 | 0 | 138 | 0 | 50 | 41 + 86 |
| C (prog × CA) | 13 | 13 | 13 | 13 | 0 | 13 | 0 | 0 + 26 |
| D (prog × région) | 0 | 0 | 0 | 0 | 31 | 0 | 32 | 78 (+2 en `Info BD`) |

Toutes les formules des inventaires d'exercices ont une **valeur en cache lisible** (« sans valeur en cache = 0 »). Cas sans cache lisible : `Sommaire` de `Depenses_SAD.xlsx` (ArrayFormula) et, chez Samuel, `Par grandes catégories` (736 `SUMIF`), `Feuil1` (47), `$ par capita` (31), `Nbr DI TSA` (30), `Historique des dépenses` (10), `Depenses SAD22-23` (16). **À vérifier** : fraîcheur des caches (`openpyxl data_only=True`) et recalcul des sommes triviales si un cache manque.

### 3.2 Fusions

0 dans la plupart des feuilles ; 1 fusion dans `Abréviation programme` (matrices 2013-2014 / 2014-2015) ; **23 fusions** dans la vue A 2024-2025 ; 1 dans `Syntése 2_2425` ; 2 dans `Info BD` ; 22 dans `Par grandes catégories`, 1 dans `Budgets en DI-TSA`, 1 dans `Tx natalité`, 1 dans `Tech data` (Samuel).

### 3.3 Lignes/colonnes à exclure de l'ingestion

- Titres et mentions d'en-tête : `VERSION FINALE`, `DOCUMENT DE TRAVAIL`, `DGCFIB`/`DGFIB` + code + date, `Excluant les coûts additionnels…`, `Incluant les organismes communautaires`, `Incluant les activités de soutien`, `Source : AS-471…`, `Description des sources des données`, blocs `Santé Québec` / privés / nordiques en 2024-2025.
- Lignes de total : `TOTAL QUÉBEC`, `TOTAL `, `Ensemble Québec`, `Total`, `TOTAL Santé Québec (CDN)`, `TOTAL régions 10, 17 et 18`, `TOTAL moins régions 10, 17 et18`, `Total Québec`, `TOTAL régions nordiques (CDN)`.
- Colonnes/lignes de pourcentage : `Pourcentage`, colonnes `%`, `Tx variation` (taux non additifs).
- Notes de bas de page : `N. B. …`, `ANNÉE 2012-2013`, `* Les dépenses du CSSS La Pommeraie…`, `Donnée absente au 16 décembre 2024`, notes 1–3 de la vue A 2024-2025, `Les charges non réparties sont incluses`.
- Lignes spéciales à traiter à part : `Crédits des organismes communautaires` (vue C) et code `8888` (matrice) — **à vérifier**.
- Lignes « responsabilité » de 2024-2025 : ` Santé Québec - Siège social`, `Établissements sous la gouverne de MSSS`.

### 3.4 Unités

Montants en **$ courants avec centimes** (2013-2014 à 2021-2022 ; décisions `evaluation.md` §8 : dollars courants partout dans les sources brutes) ; vue A en **entiers** dès 2016-2017 ; `Depenses SAD22-23` : `GRAND TOTAL` arrondi à l'entier. Aucune mention « milliers de $ » dans les extraits — **à vérifier**. Les `%` sont des taux (non additifs).

---

## 4. Inconnues restantes (à vérifier)

1. **Cache des formules** : lire les xlsx avec `openpyxl data_only=True` et vérifier que chaque formule a une valeur en cache ; sinon recalculer les sommes triviales. Cas connus sans cache lisible : `Sommaire` de `Depenses_SAD.xlsx` (ArrayFormula).
2. **Programmes avant/après 2016-2017** : les noms sont identiques (§2.1) ; la décision « ne pas relier » a été prise en croyant la nomenclature changée. Confirmer avec Samuel si les séries peuvent être reliées, après vérification d'une éventuelle continuité des totaux 2015-2016 / 2016-2017 par programme et par région ; si une source documente un changement de périmètre, table à part. Vérifier aussi la signification des blocs `SANTÉ PHYSIQUE`, `SANTÉ PUBLIQUE`, `ENSEMBLE DES CLIENTÈLES` de la vue B avant 2016-2017.
3. **Texte complet des notes tronquées** dans les inventaires : « Excluant les coûts additionnels relatifs à la… », « * Les dépenses du CSSS La Pommeraie et du CSSS d'… », « ** le chiffre est de 7,3 % car il exclut les montants du dépi… », les 3 notes « N. B. … » des vues C/D, notes 1–3 de la vue A 2024-2025, « Source : AS-471 pages 650, 700 et 701… ».
4. **Liste exhaustive des codes C/A et de leurs libellés par exercice** (les inventaires ne donnent que les 12 premières lignes et les valeurs distinctes des colonnes 1–2 ; libellés raccourcis à partir de 2021-2022 ; nouveaux codes 40xx en 2024-2025 ; colonne c/a 6864 sans libellé visible).
5. **Colonne `%` de la vue D** : formule exacte et période de présence (jusqu'en 2016-2017 ; ligne `Pourcentage` certaines années après) — à vérifier.
6. **Unité affichée** : confirmer l'absence de « milliers de $" et la présence éventuelle d'unités dans les cellules d'en-tête non reproduites dans les extraits.
7. **Mêmes totaux entre les xlsx MSSS et les 3 classeurs de Samuel** : échantillons identiques constatés (§2.5) ; comparaison exhaustive à faire (notamment `Sommaire` DI-TSA et `Budgets en DI-TSA` vs vue D).
8. **Signification de `(CDN)`** dans les totaux 2022-2023 à 2024-2025 et des blocs « Santé Québec / MSSS / privés / nordiques » de 2024-2025 ; rôle de la feuille `Info BD`.
9. **Valeurs négatives, `N/A`, cellules vides** (ex. −8 040,33 en 2023-2024 dans `historique.xlsx`, `N/A` dans `Feuil1`, `Santé publique` vide en 2021-2022) : règle de traitement à définir.
10. **Feuilles « matrice méthodologique »** (2013-2014, 2014-2015 uniquement) : rôle exact (répartition des dépenses des CA non exclusifs par programme) et utilité pour l'ingestion — à vérifier.

---

## 5. Recommandation sur le modèle de données (étapes 2 et 3 du plan `evaluation.md`)

1. **Format `dataset.json` pour ce jeu** (patron : `explorer/datasets/as485/dataset.json`) : un dossier `explorer/datasets/contours-depenses-programmes/` avec `dataset.json` déclarant `id`, `titre`, `dossier_source` (`Contours financiers/`), `periodes` (12 exercices, chacun listant ses 4 fichiers + feuilles + format de forme : `blocs-lignes` 2013-2014…2015-2016 / `matrice` à partir de 2016-2017 / `matrice-revisee` 2024-2025), `ruptures_de_serie` (entrée « entre 2015-2016 et 2016-2017 », motif = changement de forme et de nomenclature ; périodes affichées séparément, sans relier les programmes), `dimensions` (`territoire` : québec > rss ; `centre_activites` : code + nom ; `programme` : nomenclature par période ; `mesure`), `mesures` (montant en `$` courants, agrégation `somme` ; `%` en `taux_non_additif`), `vues` (`tableau: true`, `temporelle: true`, `formulaire: false`, `demographique: false`), `corrections` à part.
2. **Schéma des observations normalisées** (CSV long `;` UTF-8, patron de `evaluation.md` annexe A.3) : `jeu;exercice;vue;programme;sous_programme;territoire;centre_activites;mesure;unite;valeur;source` — pour ce jeu : `exercice` (2013-2014…2024-2025), `programme` (nomenclature de la période), `sous_programme` (mesure de la vue B avant 2016-2017 : sous-total services, activités de soutien… ; service SAD avec code c/a en vue A ; vide sinon), `territoire` (RSS 01–18 ou Québec), `centre_activites` (code C/A, vue C seulement), `mesure` (programme en vue C/D, service en vue A, `GRAND TOTAL`/`SOUS-TOTAL` en vue B après 2016-2017), `unite` = `$`, `valeur`.
3. **Règles d'ingestion par période de forme** : (a) 2013-2014…2015-2016, vue B = lire les blocs (détecter les lignes de programme en colonne 1, puis 18 RSS + `TOTAL ` par bloc) × 5 mesures ; (b) 2016-2017…2024-2025, vue B = matrice 7 programmes × RSS, exclure `TOTAL QUÉBEC`/`Pourcentage`/lignes « régions 10, 17 et 18 » ; (c) vue C = matrice C/A × 11 programmes, exclure la ligne `Crédits des organismes communautaires` (à confirmer) et les notes N. B. ; (d) vue D = matrice RSS × programmes, ignorer les colonnes/lignes `%` ; (e) 2024-2025 = gérer les blocs Santé Québec/MSSS/nordiques et la feuille `Info BD` séparément ; (f) partout : ignorer titres, dates, codes DGCFIB, totaux et notes de pied ; (g) formules : valeur en cache d'abord, sinon recalcul des sommes.
4. **Rupture de série 2015-2016 / 2016-2017** : décision en vigueur = deux périodes affichées **séparément** dans les vues temporelles, rupture signalée, **aucun appariement** (`evaluation.md` §8). Le constat montre toutefois que la rupture est surtout de **forme** (noms de programmes identiques) : prévoir dans `dataset.json` un champ de rupture à deux positions (« affichée séparément » ou « reliée »), à trancher une fois la continuité des totaux vérifiée ; les équivalences ne portent que sur les niveaux stables (RSS, codes C/A) au sein d'une même période de nomenclature.
5. **Ordre de travail et effort relatif** (cohérent avec `evaluation.md` §7) : (1) modèle générique + `dataset.json` du jeu — **M** ; (2) gabarit « tableau hiérarchique » (2e type de gabarit, rendu repliable + export) — **M** ; (3) ingestion des 4 vues × 12 exercices avec les règles par période — **L** (ruptures de forme, formules, 2024-2025 révisé) ; (4) vues temporelles/thématiques avec rupture signalée — **M** ; (5) import des 3 xlsx de Samuel comme jeux dérivés (hors Git) — **M** ; (6) vue « $ constants » optionnelle (donnée dérivée, indice documenté) — **S–M**.

---

## 6. Vérifications faites à la relecture

Ouverture directe des xlsx (lecture seule) : dimensions et nombre de formules des vues B 2013-2014, 2014-2015, 2016-2017 et de la vue A 2024-2025 (conformes) ; valeurs en cache présentes pour ces formules ; noms des programmes de la vue B 2013-2014 ; 289 codes C/A en 2013-2014 (vue C) ; aucune mention « milliers »/« en $ » dans les 12 premières lignes de tous les xlsx des Contours. Le reste du tableau est tiré des inventaires et n'a pas été revérifié fichier par fichier.

## 7. Inventaires lus

- `_inventaire/2013-2014.txt`, `2014-2015.txt`, `2015-2016.txt`, `2016-2017.txt`, `2017-2018.txt`, `2018-2019.txt`, `2019-2020.txt`, `2020-2021.txt`, `2021-2022.txt`, `2022-2023.txt`, `2023-2024.txt`, `2024-2025.txt` (un par exercice).
- `_inventaire/Depenses_SAD.txt`, `_inventaire/historique.txt`, `_inventaire/historique_par_region.txt` (les trois xlsx de Samuel).
- `_inventaire/evaluation.md` (§5, §6, §7, §8 lus en particulier) et `explorer/datasets/as485/dataset.json`.

Les inventaires sont des extraits (12 premières lignes et colonnes, 2 dernières lignes, valeurs distinctes des colonnes 1 et 2) : tout ce qui n'y figure pas est listé « à vérifier » au §4.

*Licences : ce constat et toute transformation future des données sont sous CC BY 4.0 (© Samuel Ragot) ; le code sous MIT. Les fichiers sources du MSSS et de Samuel ne sont jamais modifiés.*
