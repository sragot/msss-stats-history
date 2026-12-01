# Rapport de contrôle — ingestion des Contours financiers (vues B et D)

Généré par `explorer/build_contours.py` (lecture seule des xlsx, valeurs en cache). Données transformées sous CC BY 4.0 (© Samuel Ragot) ; code sous MIT.

## 1. Couverture par exercice et par vue

| Exercice | Vue | Fichier | Feuille | Forme détectée | Observations |
|---|---|---|---|---|---|
| 2013-2014 | B | Depenses-de-services-a-domicile-par-programme-et-par-region-2013-2014.xlsx | Dépenses par prog 1314 | blocs-lignes | 684 |
| 2013-2014 | D | Depenses-par-programme-et-par-region-2013-2014(1).xlsx | Par région | matrice | 247 |
| 2014-2015 | B | 06-Contour-Financier-SAD-par-prog-et-region-2014-15.xlsx | Dépenses par prog 1415 | blocs-lignes | 684 |
| 2014-2015 | D | 04-Contour-Financier-Depenses-prog-Regions-2014-15.xlsx | Par région | matrice | 247 |
| 2015-2016 | B | Depenses_de_services_a_domicile_par_programme_et_par_region_1516.xlsx | Dépenses par prog | blocs-lignes | 676 |
| 2015-2016 | D | Depenses_par_programme_et_par_regions_1516.xlsx | Par région | matrice | 247 |
| 2016-2017 | B | depenses-de-services-a-domicile-par-programme-et-par-region-1617.xlsx | Dépenses SAD par prog 1617 | matrice | 152 |
| 2016-2017 | D | depenses-par-programme-et-par-region-1617.xlsx | Dépenses par région prog 1617 | matrice | 247 |
| 2017-2018 | B | depenses-de-services-a-domicile-par-programme-et-par-region-1718.xlsx | Dépenses SAD par prog 1718 | matrice | 152 |
| 2017-2018 | D | depenses-par-programme-et-par-region-1718.xlsx | Dépenses par région prog 1718 | matrice | 247 |
| 2018-2019 | B | depenses-de-services-a-domicile-par-programme-et-par-region-1819.xlsx | Dépenses SAD par région 1819 | matrice | 152 |
| 2018-2019 | D | depenses-par-programme-et-par-region-1819.xlsx | Dépenses par région prog 1819 | matrice | 247 |
| 2019-2020 | B | depenses-de-services-a-domicile-par-programme-et-par-region-1920.xlsx | Dépenses SAD par région 1920 | matrice | 152 |
| 2019-2020 | D | depenses-par-programme-et-par-region-1920.xlsx | Dépenses par région prog 1920 | matrice | 247 |
| 2020-2021 | B | depenses-de-services-a-domicile-par-programme-et-par-region-2021.xlsx | Dépenses SAD par région 2021 | matrice | 152 |
| 2020-2021 | D | depenses-par-programme-et-par-region-2021.xlsx | Dépenses par région prog 2021 | matrice | 247 |
| 2021-2022 | B | depenses-de-services-a-domicile-par-programme-et-par-region-2022.xlsx | Dépenses SAD par région 2122 | matrice | 133 |
| 2021-2022 | D | depenses-par-programme-et-par-region-2022.xlsx | Dépenses par région prog 2122 | matrice | 246 |
| 2022-2023 | B | depenses-services-a-domicile-par-programme-et-par-region-2023(1).xlsx | Dépenses SAD par région 2223 | matrice | 152 |
| 2022-2023 | D | depenses-programme-et-region_22-23.xlsx | Dépenses par région prog 2223 | matrice | 247 |
| 2023-2024 | B | depenses-services-a-domicile-par-programme-et-par-region-2324.xlsx | Dépenses SAD par région 2324 | matrice | 133 |
| 2023-2024 | D | depenses_par_programme_et_par_region_2324.xlsx | Dépenses par région prog 2324 | matrice | 247 |
| 2024-2025 | B | depenses-services-a-domicile-par-programme-et-par-region-2425.xlsx | Dépenses SAD par région 2425 | matrice-revisee | 128 |
| 2024-2025 | D | depenses_par_programme_et_par_region_2425.xlsx | Dépenses par région prog. 2425 | matrice-revisee | 255 |

## 2. Totaux recalculés (somme des régions) vs total du fichier (total Québec)

317 groupes (exercice × vue × programme × mesure) sans écart (> 0,01 $), 30 avec écart :

| Exercice / vue / programme / mesure | Total du fichier | Somme des régions | Écart |
|---|---|---|---|
| 2021-2022 / B / Santé physique / depense | 225408119.88 | 225719660.88 | +311541.00 |
| 2022-2023 / D / Administration / depense | 2267349590.00 | 2267349590.30 | +0.30 |
| 2022-2023 / D / Déficience intellectuelle et TSA / depense | 1562407104.00 | 1562407104.37 | +0.37 |
| 2022-2023 / D / Déficience physique / depense | 1113190438.00 | 1113190438.15 | +0.15 |
| 2022-2023 / D / Dépendances / depense | 225354479.80 | 225354479.76 | -0.04 |
| 2022-2023 / D / Gestion des bâtiments et des équipements / depense | 2456687515.00 | 2456687515.40 | +0.40 |
| 2022-2023 / D / Jeunes en difficulté / depense | 2092159081.00 | 2092159080.81 | -0.19 |
| 2022-2023 / D / Santé mentale / depense | 1979273288.00 | 1979273288.01 | +0.01 |
| 2022-2023 / D / Santé physique / depense | 12213512663.00 | 12213512663.27 | +0.27 |
| 2022-2023 / D / Santé publique / depense | 1093586571.00 | 1093586570.70 | -0.30 |
| 2022-2023 / D / Services généraux / depense | 1684752448.00 | 1684752448.09 | +0.09 |
| 2022-2023 / D / Soutien aux services / depense | 2468174604.00 | 2468174603.80 | -0.20 |
| 2022-2023 / D / Soutien à l'autonomie des PA / depense | 6446228260.00 | 6446228259.59 | -0.41 |
| 2024-2025 / B /  / GRAND TOTAL | 3111948179.76 | 3085994893.02 | -25953286.74 |
| 2024-2025 / B / Déficience intellectuelle et TSA / depense | 227879944.80 | 227789990.60 | -89954.19 |
| 2024-2025 / B / Déficience physique / depense | 469781085.16 | 468573250.84 | -1207834.32 |
| 2024-2025 / B / Santé mentale / depense | 8410934.20 | 8371823.93 | -39110.26 |
| 2024-2025 / B / Santé physique / depense | 237409369.04 | 236223059.33 | -1186309.71 |
| 2024-2025 / B / Services généraux / depense | 226933229.05 | 216110164.40 | -10823064.66 |
| 2024-2025 / B / Soutien à l'autonomie des PA / depense | 1941455381.63 | 1928848368.04 | -12607013.59 |
| 2024-2025 / D /  / GRAND TOTAL | 43213917410.98 | 42715476044.98 | -498441366.00 |
| 2024-2025 / D / Administration / depense | 3277912662.11 | 3230847019.11 | -47065643.00 |
| 2024-2025 / D / Gestion des bâtiments et des équipements / depense | 2667033660.50 | 2664352956.50 | -2680704.00 |
| 2024-2025 / D / Jeunes en difficulté / depense | 2541364385.27 | 2538862346.48 | -2502038.78 |
| 2024-2025 / D / Santé mentale / depense | 2364310070.60 | 2319930418.60 | -44379652.00 |
| 2024-2025 / D / Santé physique / depense | 14856969972.91 | 14847173903.67 | -9796069.25 |
| 2024-2025 / D / Santé publique / depense | 659334476.47 | 659252856.47 | -81620.00 |
| 2024-2025 / D / Services généraux / depense | 2463751412.67 | 2449906469.70 | -13844942.97 |
| 2024-2025 / D / Soutien aux services / depense | 2867273002.06 | 2867081736.06 | -191266.00 |
| 2024-2025 / D / Soutien à l'autonomie des PA / depense | 8080673897.40 | 7702774467.40 | -377899430.00 |

Doublons de régions signalés (somme incluant chaque occurrence) :

- ('2024-2025', 'D', '', 'GRAND TOTAL') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)
- ('2024-2025', 'D', 'Administration', 'depense') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)
- ('2024-2025', 'D', 'Gestion des bâtiments et des équipements', 'depense') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)
- ('2024-2025', 'D', 'Santé mentale', 'depense') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)
- ('2024-2025', 'D', 'Santé physique', 'depense') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)
- ('2024-2025', 'D', 'Santé publique', 'depense') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)
- ('2024-2025', 'D', 'Services généraux', 'depense') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)
- ('2024-2025', 'D', 'Soutien aux services', 'depense') / RSS 09 : 2 occurrences (somme incluant chaque occurrence)

## 3. Cellules et lignes non reconnues ou ignorées

- ligne 5, colonne C : colonne « % » ignorée
- ligne 5, colonne E : colonne « % » ignorée
- ligne 5, colonne G : colonne « % » ignorée
- ligne 5, colonne I : colonne « % » ignorée
- ligne 5, colonne K : colonne « % » ignorée
- ligne 5, colonne M : colonne « % » ignorée
- ligne 5, colonne O : colonne « % » ignorée
- ligne 5, colonne Q : colonne « % » ignorée
- ligne 5, colonne S : colonne « % » ignorée
- ligne 5, colonne U : colonne « % » ignorée
- ligne 5, colonne W : colonne « % » ignorée
- ligne 5, colonne Y : colonne « % » ignorée
- ligne 5, colonne AA : colonne « % » ignorée
- 2013-2014/D ligne 25 : ligne « Pourcentage » ignorée
- ligne 5, colonne C : colonne « % » ignorée
- ligne 5, colonne E : colonne « % » ignorée
- ligne 5, colonne G : colonne « % » ignorée
- ligne 5, colonne I : colonne « % » ignorée
- ligne 5, colonne K : colonne « % » ignorée
- ligne 5, colonne M : colonne « % » ignorée
- ligne 5, colonne O : colonne « % » ignorée
- ligne 5, colonne Q : colonne « % » ignorée
- ligne 5, colonne S : colonne « % » ignorée
- ligne 5, colonne U : colonne « % » ignorée
- ligne 5, colonne W : colonne « % » ignorée
- ligne 5, colonne Y : colonne « % » ignorée
- ligne 5, colonne AA : colonne « % » ignorée
- 2014-2015/D ligne 25 : ligne « Pourcentage » ignorée
- ligne 5, colonne C : colonne « % » ignorée
- ligne 5, colonne E : colonne « % » ignorée
- ligne 5, colonne G : colonne « % » ignorée
- ligne 5, colonne I : colonne « % » ignorée
- ligne 5, colonne K : colonne « % » ignorée
- ligne 5, colonne M : colonne « % » ignorée
- ligne 5, colonne O : colonne « % » ignorée
- ligne 5, colonne Q : colonne « % » ignorée
- ligne 5, colonne S : colonne « % » ignorée
- ligne 5, colonne U : colonne « % » ignorée
- ligne 5, colonne W : colonne « % » ignorée
- ligne 5, colonne Y : colonne « % » ignorée
- ligne 5, colonne AA : colonne « % » ignorée
- 2015-2016/D ligne 25 : ligne « Pourcentage » ignorée
- 2016-2017/B ligne 25 : ligne « Pourcentage » ignorée
- 2016-2017/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2016-2017/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- ligne 4, colonne C : colonne « % » ignorée
- ligne 4, colonne E : colonne « % » ignorée
- ligne 4, colonne G : colonne « % » ignorée
- ligne 4, colonne I : colonne « % » ignorée
- ligne 4, colonne K : colonne « % » ignorée
- ligne 4, colonne M : colonne « % » ignorée
- ligne 4, colonne O : colonne « % » ignorée
- ligne 4, colonne Q : colonne « % » ignorée
- ligne 4, colonne S : colonne « % » ignorée
- ligne 4, colonne U : colonne « % » ignorée
- ligne 4, colonne W : colonne « % » ignorée
- ligne 4, colonne Y : colonne « % » ignorée
- ligne 4, colonne AA : colonne « % » ignorée
- 2017-2018/B ligne 25 : ligne « Pourcentage » ignorée
- 2017-2018/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2017-2018/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- ligne 4, colonne O : colonne « % » ignorée
- 2018-2019/B ligne 25 : ligne « Pourcentage » ignorée
- 2018-2019/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2018-2019/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- 2019-2020/B ligne 25 : ligne « Pourcentage » ignorée
- 2019-2020/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2019-2020/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- 2020-2021/B ligne 25 : ligne « Pourcentage » ignorée
- 2020-2021/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2020-2021/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- 2020-2021/D ligne 24 : ligne « Pourcentage » ignorée
- 2021-2022/B ligne 25 : ligne « Pourcentage » ignorée
- 2021-2022/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2021-2022/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- 2021-2022/D ligne 24 : ligne « Pourcentage » ignorée
- 2022-2023/B ligne 25 : ligne « Pourcentage » ignorée
- 2022-2023/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2022-2023/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- 2022-2023/D ligne 24 : ligne « Pourcentage » ignorée
- 2023-2024/B ligne 25 : ligne « Pourcentage » ignorée
- 2023-2024/B ligne 27 : sous-total « TOTAL régions 10, 17 et18 » non ingéré
- 2023-2024/B ligne 28 : sous-total « TOTAL moins régions 10, 17 et18 » non ingéré
- 2023-2024/D ligne 23 : ligne « Pourcentage » ignorée
- 2024-2025/B ligne 22 : sous-total « TOTAL  Santé Québec » non ingéré
- 2024-2025/B ligne 23 : ligne « Pourcentage » ignorée
- 2024-2025/B ligne 25 : sous-total « TOTAL régions 10, 17 et 18 » non ingéré
- 2024-2025/D ligne 4 : ligne non reconnue «  Santé Québec - Siège social » ignorée
- 2024-2025/D ligne 21 : sous-total « TOTAL Santé Québec (CDN) » non ingéré
- 2024-2025/D ligne 22 : ligne « Pourcentage » ignorée
- 2024-2025/D ligne 28 : sous-total « TOTAL régions nordiques (CDN) » non ingéré
- 2024-2025/D ligne 29 : ligne « Pourcentage » ignorée
- 2024-2025/D ligne 32 : ligne « Pourcentage » ignorée

## 4. Valeurs négatives et cellules vides

- Cellules vides (non écrites) : 288 — ex. ['2013-2014/B E8', '2013-2014/B E9', '2013-2014/B E10', '2013-2014/B E11', '2013-2014/B E12']
- Valeurs négatives (écrites, signalées) : 0


## 5. Erreurs de lecture

- Aucune.

## 6. Comparaison avec les xlsx de Samuel (hors Git, lecture seule)

- 2013-2014 (feuille « Dépenses par prog 1314 », forme blocs-lignes) : 684 cellules communes, 684 identiques, 0 différentes.
- 2014-2015 (feuille « Dépenses par prog 1415 », forme blocs-lignes) : 684 cellules communes, 684 identiques, 0 différentes.
- 2015-2016 (feuille « Dépenses par prog 15-16 », forme blocs-lignes) : 676 cellules communes, 676 identiques, 0 différentes.
- 2016-2017 (feuille « Dépenses SAD par prog 1617 », forme matrice) : 152 cellules communes, 152 identiques, 0 différentes.
- 2017-2018 (feuille « Dépenses SAD par prog 1718 », forme matrice) : 152 cellules communes, 152 identiques, 0 différentes.
- 2018-2019 (feuille « Dépenses SAD par région 1819 », forme matrice) : 152 cellules communes, 152 identiques, 0 différentes.
- 2019-2020 (feuille « Dépenses SAD par région 1920 », forme matrice) : 152 cellules communes, 152 identiques, 0 différentes.
- 2020-2021 (feuille « Dépenses SAD par région 2021 », forme matrice) : 152 cellules communes, 152 identiques, 0 différentes.
- 2021-2022 (feuille « Dépenses SAD par région 2122 (2 », forme matrice) : 133 cellules communes, 133 identiques, 0 différentes.
- 2022-2023 (feuille « Depenses SAD22-23 », forme matrice) : 152 cellules communes, 20 identiques, 132 différentes.
  - écart ('2022-2023', 'Services généraux', 'depense', '01') : contours=11456498.27005236 / Samuel=9710144.051522873
  - écart ('2022-2023', 'Santé physique', 'depense', '01') : contours=14429038.499923576 / Samuel=12229569.547046864
  - écart ('2022-2023', 'Santé mentale', 'depense', '01') : contours=16560.186913746453 / Samuel=14035.859532485847
  - écart ('2022-2023', "Soutien à l'autonomie des PA", 'depense', '01') : contours=49442457.81636402 / Samuel=41463097.57613475
  - écart ('2022-2023', 'Déficience intellectuelle et TSA', 'depense', '01') : contours=3234014.4223449887 / Samuel=2741042.2596370582
  - écart ('2022-2023', 'Déficience physique', 'depense', '01') : contours=21560468.558543686 / Samuel=18273930.70612597
  - écart ('2022-2023', '', 'GRAND TOTAL', '01') : contours=100139037.75414237 / Samuel=84431820
  - écart ('2022-2023', 'Services généraux', 'depense', '02') : contours=6489355.891942349 / Samuel=5369356.566748361
  - écart ('2022-2023', 'Santé physique', 'depense', '02') : contours=13287458.207252104 / Samuel=10994172.945436802
  - écart ('2022-2023', 'Santé mentale', 'depense', '02') : contours=67188.74452147922 / Samuel=55592.62469422095
- « Budgets en DI-TSA » vs vue D (colonne DI-TSA) : 209 cellules communes, 203 identiques, 6 différentes.
  - écart ('2022-2023', '03') : vue D=137172851.8 / Samuel=137172851.7943159
  - écart ('2022-2023', '04') : vue D=104785481.5 / Samuel=104785481.48940048
  - écart ('2022-2023', '06') : vue D=379791496.7 / Samuel=379791496.65415823
  - écart ('2022-2023', '15') : vue D=100824755.1 / Samuel=100824755.06531587
  - écart ('2022-2023', '16') : vue D=293609617.0 / Samuel=293609617.04085886
  - écart ('2022-2023', 'QC') : vue D=1562407104.0 / Samuel=1562407104.301844

## 7. Non couvert

- Vues par centre d'activités : vue A (SAD par CA × région) et vue C (dépenses par programme × CA) pour les 12 exercices.
- Feuilles de 2024-2025 : « Syntése » (vue B), « Par CA_SQ_MSSS » (vue C), « Info BD » (vue D).

Feuilles rencontrées et listées comme non couvertes :

- 2024-2025 / vue B / depenses-services-a-domicile-par-programme-et-par-region-2425.xlsx / feuille « Syntése 2_2425 »
- 2024-2025 / vue D / depenses_par_programme_et_par_region_2425.xlsx / feuille « Info BD »

- Feuilles « matrice méthodologique » (2013-2014, 2014-2015) et documents associés.
