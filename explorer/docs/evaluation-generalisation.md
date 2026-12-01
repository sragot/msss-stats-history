# Évaluation — généralisation des visualiseurs à trois familles de jeux de données

**Statut : évaluation seulement. Aucune implémentation n'est proposée ici en code ; ce document décrit ce qui existe, ce qui est réutilisable, ce qu'il faut abstraire et un plan.**

- Dépôt : `msss-stats-history` (branche courante : `claude/eval-generalisation`). Visualiseurs examinés : `explorer/site/` (explorateur de formulaire AS-485, vue thématique/temporelle, page Démographie, menu et fil d'Ariane communs, export CSV, URL stable, bouton « Citer », unités affichées partout).
- **Périmètre retenu (décision Samuel, §8)** : (a) les dépenses par programmes des Contours financiers, (b) l'AS-485 (existant), (c) l'AS-484 (déficience physique — seul gabarit AS en déficience physique d'après `README.md` à la racine). AS-478, AS-480, AS-481, les Comptes de la santé et les jeux hors MSSS restent en **archive brute** : ils sont déplacés dans l'annexe « Hors périmètre (archive brute) » et retirés du plan actif (§7).
- Licences du projet : transformation (gabarits, équivalences, corrections, données du visualiseur) sous **CC BY 4.0**, © Samuel Ragot (`LICENCE-DONNEES.md`) ; code sous **MIT** (`LICENSE`). Les fichiers sources du MSSS (CSV/PDF/xlsx) et ceux de Samuel ne sont **jamais modifiés** ; les corrections restent gardées à part (`explorer/corrections/`), **pour tous les jeux** (décision §8).
- Règle suivie dans ce document : tout ce qui n'a pas été constaté dans un fichier lu est marqué **« à vérifier »**.

---

## 0. Résumé

| Famille (par priorité) | Faisabilité | Effort global | Idée principale |
|---|---|---|---|
| 1. Dépenses par programmes des Contours financiers (dossiers `Contours financiers/` + les 3 xlsx de Samuel, **hors Git** §8) | Faisable, mais c'est un **autre type de gabarit** (tableaux croisés hiérarchiques en $, pas un formulaire page/ligne/colonne) | **L** | Nouveau type de gabarit « tableau » + modèle de données générique ; les deux périodes de nomenclature (avant 2016-2017 / à partir de 2016-2017) sont affichées **séparément, avec rupture de série signalée**, sans relier les programmes (décision §8) |
| 2. AS-484 (déficience physique) | **Très faisable** : même schéma de BD (CSV ancien/nouveau, zip) déjà lu par `build_db.py`, formulaire PDF disponible, réforme 2015 déjà modélisée | **M** | Paramétrer le pipeline existant par jeu de données (`dataset.json`) ; constat préalable de la numérotation des pages (Samuel peut OCRiser une feuille par année) avant l'extraction des gabarits |
| 3. AS-485 (existant) | **Déjà en production** : sert de patron et de référence | — | Aucun travail d'ingestion ; seulement l'abstraction vers le modèle générique (§7 étapes 1–2) |

**Hors périmètre (archive brute)** : AS-478, AS-480, AS-481, Comptes de la santé et jeux compilés hors MSSS — déplacés dans l'annexe « Hors périmètre (archive brute) », retirés du plan actif (§7) ; les décisions antérieures sur AS480, AS481 et les Comptes de la santé y sont conservées pour mémoire (décision §8).

---

## 1. Ce qui existe aujourd'hui (constaté dans les fichiers lus)

Pipeline (voir `explorer/README.md`) :

```
AS485/<exercice>/ (CSV ou ZIP, lus sans modification)
  → build_db.py            → explorer/as485.sqlite (valeurs, cellules, cellules_region/quebec,
                               etablissements avec successeur CISSS/CIUSSS, corrections)
  → build_gabarits.py      → explorer/gabarits/<famille>.json  (via extract_gabarits.py sur les PDF,
                               couverture.py → COUVERTURE.md)   5 familles : 2010-2011, 2011-2013,
                               2013-2015, 2015-2023, 2023-2025
  → build_equivalences.py  → explorer/equivalences/ (equivalences.csv, series.json, RAPPORT.md,
                               ruptures.csv, manuelles.csv) + explorer/themes.json
  → build_site.py          → explorer/site/data/*.js (meta.js, <exercice>.js, gabarits/<famille>.js
                               avec unites + poids, series.js ; ~4 Mo) ; unites.py déduit l'unité de
                               chaque cellule des libellés
  → build_demographie.py   → site/data/population.js (population ISQ, explorer/demographie/population_isq.csv)
  → build_accueil.py       → pages racine (index, rapports, a-propos, utiliser) + menu.css + injection
                               du menu/fil d'Ariane dans les 3 pages de explorer/site/
```

Vues du site (`explorer/site/`) :

- `index.html` + `app.js` : explorateur de formulaire. État complet dans l'URL (`?annee=…&portee=quebec|region|etab&id=…&page=…`), `history.pushState`/`popstate`, « Copier le lien », export CSV (séparateur `;`, BOM UTF-8, colonnes incluant `unite` et `remarque`), dialog « Citer » (APA + BibTeX avec l'URL stable), agrégation par sommes, moyennes pondérées/médianes pondérées pour les lignes non additives (`poids` du gabarit, `combinerMoyennes`), clic sur une valeur → série dans `temps.html`. Unités affichées par bloc, par colonne, par ligne ou par cellule (`modeUnites`), et dans l'export.
- `temps.html` + `temps.js` : `?vue=theme&theme=…&col=total|toutes&portee=…` (lignes du thème × exercices, sparklines, liens vers la page brute) et `?vue=serie&serie=<famille:page:ligne.colonne>` (graphique SVG + tableau). Export, lien, « Citer » comme dans l'explorateur.
- `demographie.html` + `demographie.js` : portrait d'un exercice (page 23, ou pages 4A/4B ligne 08 avant 2013-2014) avec colonnes calculées (45 ans et plus, % 45 ans et plus), historique par groupe d'âge harmonisé, population ISQ au 1er juillet N+1, prévalence pour 1 000 habitants. Export, lien, « Citer ».
- Chrome commun : `menu.css` + menu/fil d'Ariane générés par `build_accueil.py` (`MENU`, `menu()`, `menu_visualiseur()`) et injectés dans les trois pages ; `style.css` partagé (`.barre`, `.choix`, `.feuille`, `.bloc`, `table.form`, `.v`, `.u`, `.notes`, `.avis`, `dialog`).

Points **codés en dur pour l'AS-485** (à abstraire) : le global `window.AS485`, les noms d'export `AS485_…`, les chaînes `FORM_NOM`, le jeton `"AS-485"` dans `extract_gabarits.py:find_page`, la logique page 23 / 4A-4B ligne 08 dans `demographie.js`, le marqueur `zeros_omis` (2024-2025), la référence de famille `"2015-2023"` dans `themes.json`, le format d'identifiant de série `famille:page:ligne.colonne`, et la table `etablissements.successeur` (logique CISSS/CIUSSS).

---

## 2. Structure des sources examinées

Sources : extraits d'inventaire dans `_inventaire/` (un fichier par xlsx/dossier ; premières lignes et valeurs distinctes). Les xlsx et PDF eux-mêmes n'ont pas été ouverts par le rédacteur (Mistral Vibe) ; `_inventaire/` est un dossier temporaire, non versionné, produit par script en lecture seule.

### 2.1 Les trois xlsx de Samuel (inventaire : `_inventaire/Depenses_SAD.txt`, `historique.txt`, `historique_par_region.txt`)

Les trois xlsx de Samuel restent **hors Git** (non versionnés — décision §8).

**`Depenses_SAD.xlsx`** (146 809 o, 11 feuilles) — dépenses de services à domicile (SAD), en $ :

| Feuille | Dimensions | Contenu constaté |
|---|---|---|
| `Dépenses par prog 1314`, `Dépenses par prog 1415`, `Dépenses par prog 15-16` | 230 lignes × 7–8 col | Blocs par programme en lignes (`SERVICES GÉNÉRAUX`, `DÉFICIENCE PHYSIQUE`, `DÉFICIENCE INTELLECTUELLE ET TSA`, `SOUTIEN À L'AUTONOMIE DES PA`, `SANTÉ MENTALE`, `TOTAL`), chacun × 18 RSS + `TOTAL ` ; colonnes = mesures : `SOUS-TOTAL SERVICES`, `ACTIVITÉS DE SOUTIEN`, `TOTAL SERVICES ET SOUTIEN`, `Organismes communautaires`, `GRAND TOTAL` (cellule d'en-tête `DGCFIB`/`DGFIB` avec code 42082 / 42453 / 42808). Valeurs en $ avec centimes (flottants). Tableaux nommés (`Dépenses_par_prog_1314`…). |
| `Dépenses SAD par prog 1617`, `… 1718`, `Dépenses SAD par région 1819`, `… 1920`, `… 2021`, `Dépenses SAD par région 2122 (2` | 28 × 10 | Lignes = 18 RSS + `TOTAL QUÉBEC` + `Pourcentage` + `TOTAL régions 10, 17 et18` + `TOTAL moins régions 10, 17 et18` ; colonnes = 7 programmes (`Services généraux`, `Santé physique`, `Santé mentale`, `Santé publique`, `Soutien à l'autonomie des PA`, `Déficience intellectuelle et TSA`, `Déficience physique`) + `GRAND TOTAL`. Titre en cellule : `SERVICES À DOMICILE PAR PROGRAMME AAAA-AAAA` (les feuilles 1819–2122 s'appellent « par région » mais titrent « PAR PROGRAMME » — à vérifier). `Santé publique` = 0 partout (vide en 2122). |
| `Depenses SAD22-23` | 24 × 9 | Même matrice 7 programmes, 16 formules, `GRAND TOTAL` arrondi à l'entier (ex. 84431820). |
| `Sommaire` | 47 × 12 | `SERVICES À DOMICILE EN DI-TSA PAR RÉGION` : RSS × exercices 2013-2014 à 2023-2024 ; formules matricielles (`ArrayFormula`) pour 2013-2014…2022-2023, valeur fixe pour 2023-2024. |

**Rupture de forme constatée dans les inventaires** : la forme des feuilles change à partir de la feuille **2016-2017** (programmes en colonnes × RSS en lignes, 7 programmes) ; la dernière période « avant » est **2015-2016** (programmes en blocs-lignes, 5 mesures en colonnes). Les deux périodes sont affichées séparément, sans relier les programmes (décision §8).

Dimensions communes : **exercice financier** (année), **région RSS 01–18 + Québec**, **programme/sous-programme** (nomenclature à 2 niveaux), **mesure** (les colonnes ci-dessus). Unité : **$ courants** (confirmé — décision §8, voir §6.3). Pas de niveau établissement dans ces feuilles (confirmé : région / centre d'activités seulement dans les Contours — décision §8, voir §2.2).

**`historique.xlsx`** (104 728 o, 7 feuilles) — historique DI-TSA (compilé par Samuel) :

| Feuille | Dimensions | Contenu constaté |
|---|---|---|
| `Feuil1` | 7 × 43 | 43 catégories de services en colonnes, exercices 2013-2014…2017-2018 en lignes + ligne `Variation` (formules) ; quelques `N/A`. |
| `Historique des dépenses` | 86 × 15 | Lignes = **code budgétaire** (58 codes distincts : 5516, 5526, 5536, 5546, 5556, 6120, 6140, 6173, 6178, 6370, 6390, 6430, 6531, 6542, 6552, 6561, 6564, 6565, 6602, 6800, 6805, 6865, 6870, 6880…) avec `Programme`, `Type 1` (Hébergement, Services, Médical, Sociopro, Familles, Admin, Transport, Subventions, Total), `Type 2` (RI, RTF, Soins infirmiers, Scolaire, SAD, Internat, RRAAC, Communautaire) ; colonnes = exercices 2013-2014…2023-2024. Codes créés tardivement = cellules vides avant leur création (6120, 6140, 6390) ; 2023-2024 contient des valeurs **négatives** (ex. −8040,33). |
| `Par grandes catégories` | 20 × 43 | 736 formules `SUMIF` sur `Historique des dépenses`, 22 fusions ; catégories en lignes (Communautaire, Hébergement, RI, RTF, Internat, RRAAC, Services, Soins infirmiers, Scolaire, SAD, Médical, Familles, Sociopro, Admin, Transport, Total), blocs par paire d'années (budget, portion, différence $ et %). |
| `Graphiques` | 62 × 10 | 8 graphiques (listes de libellés seulement). |
| `Nbr DI TSA` | 16 × 22 | Usagers DI / TSA / Total, exercices 2001-2002, 2004-2005, 2010-2011…2019-2020 + variations (formules) ; table de correspondance avec l'AS-485 : `P23L01C09`, `P23L02C09`, `P23L03C09` (à partir de 2013), `P04AL08C07`, `P04BL08C07` (avant 2013) — cohérent avec `demographie.js`. |
| `$ par capita DI-TSA` | 7 × 11 | Par exercice 2013-2014…2022-2023 : `Budget DI-TSA`, `Usagers`, tx variation, `$/usager`, tx variation $, **`Inflation Canada %`** (1,48 ; 0,97 ; 2,01 ; 2,13 ; 1,7 ; 1,44 ; 2,4 ; 1,02 ; 5,14 ; 5,92). |
| `Tech data` | 20 × 10 | Listes de catégories (valeurs de `Type 1`/`Type 2`). |

**`historique_par_region.xlsx`** (36 089 o, 3 feuilles) :

| Feuille | Dimensions | Contenu constaté |
|---|---|---|
| `Budgets en DI-TSA` | 25 × 14 | 18 RSS + `TOTAL QUÉBEC` + 2 notes en pied, × exercices 2013-2014…2023-2024 + `Tx variation` (formule). Notes tronquées dans l'inventaire : « RSS 16 Montérégie * Jusque 2014 les dépenses du CSSS La Pommeraie et du CSSS d'… » et « ** le chiffre est de 7,3 % car il exclut les montants du dépi… » (à vérifier en lisant la feuille). |
| `Tx natalité` | 22 × 6 | Naissances, décès, accroissement naturel et mariages par région administrative (17 régions + Québec), années 2013…2017p (p = provisoire). |
| `Feuil2` | 1 × 1 | Vide + 1 graphique. |

### 2.2 Dossier `Contours financiers/` (`_inventaire/Contours_financiers.txt`)

- `Contours financiers/2013-2014` … `2024-2025` : 12 exercices.
  - 2013-2014 : 6 fichiers (5 xlsx + 1 doc) : 3 fichiers « dépenses » + `SAD-par-Ca-201314.xlsx` + `Matrice-methodologique-Resultats-2013-2014.xlsx` + `Matrice-methodologique-Documentation-2013-2014.doc`.
  - 2014-2015 : 6 fichiers avec préfixes numérotés (`01-Contour-Financier-SAD-par-CA-2014-15.xlsx`, `03-…Depenses-prog-par-CA…`, `04-…Depenses-prog-Regions…`, `05-…Matrice-methodologique…doc`, `06-…SAD-par-prog-et-region…`, `07-…Matrice-methodologique-Contour…xlsx`).
  - 2015-2016 à 2024-2025 : **4 xlsx par exercice**, toujours les mêmes 4 vues : (a) dépenses de services à domicile par **centre d'activités** et par région, (b) SAD par **programme** et par région, (c) dépenses par programme et par **centre d'activités**, (d) dépenses par programme et par région. Noms de fichiers très hétérogènes (casse, tirets, `(1)`, `(2)`) — ex. 2024-2025 : `depenses-services-a-domicile-par-ca-et-region-2425.xlsx`, `depenses_par_programme_et_par_centre_activites_2425.xlsx`, etc.
  - `Manuel de gestion financière/` : 40 PDF nommés par **code budgétaire + date**, ex. `5516 (15-04-14).pdf`, `6531 (2015-04-01).pdf` — les mêmes codes que la colonne `Code budgétaire` de `historique.xlsx` (correspondance code ↔ programme constatée, à vérifier en détail).
  - Niveau géographique : **région** et **centre d'activités** ; **pas de niveau établissement** attendu dans les Contours financiers (décision Samuel §8 — la piste « établissement » est retirée).
- Les **Comptes de la santé** sont hors périmètre : voir l'annexe « Hors périmètre (archive brute) ».

### 2.3 Dossiers AS484 et AS485 (`_inventaire/AS484.txt`, `AS485.txt`)

Tous deux suivent le même patron : un sous-dossier par exercice, une « BD » (CSV, ou ZIP contenant un CSV, ou — tôt — xls/xlsx/PDF) + les rapports PDF par établissement + le formulaire + les explications.

| Dossier | Exercices | BD constatée | Particularités constatées |
|---|---|---|---|
| `AS485/` (référence, existant) | 2010-2011…2024-2025 | zip (2010-2011, 2012-2013, 2015-2016…2017-2018) ou CSV (2011-2012, 2013-2014, 2014-2015, 2018-2019…) | `Stats.xlsx` (dont onglet `Tech data`) ; CSV « ancien » (`;`, `PeriodeFinanciere`, `CorrespEtabInstal`, `P`/`L`/`C`) puis « nouveau » (`,`, dates, `Page`/`SousPage`/`Ligne`/`Colonne`, `NoInstallation`) ; `OCR_Formulaires/*.md` (10 fichiers). |
| `AS484/` (déficience physique, retenu) | 2010-2011…2024-2025 | zip tôt, CSV « ancien » en 2011-2013, zip 2013-2018, CSV 2018-2019+ | Codes de page avec lettre : `P09fL16C05`, `P10FL15C06` (la normalisation `page_code` de `build_db.py` gère `09f` → `9f` — constaté dans le code). ~18–19 PDF/an à partir de 2020-2021. |

Le schéma des CSV « nouveau » est identique à celui de l'AS-485 (constaté sur les extraits) ; le schéma « ancien » aussi, avec des colonnes supplémentaires ignorables par `csv.DictReader` (`build_db.py:read_year` ne lit que les colonnes utiles — constaté).

Les dossiers AS478 / AS480 / AS481 sont hors périmètre : leurs inventaires sont conservés dans l'annexe « Hors périmètre (archive brute) ».

---

## 3. Faisabilité par famille

### Famille 1 — Dépenses par programmes des Contours financiers (priorité 1)

Faisable, avec deux travails principaux :

1. **Lire quatre vues xlsx par exercice** (programme × région, programme × CA, SAD par programme × région, SAD par CA × région) plus les trois classeurs de Samuel, qui en sont des compilations dérivées (sommaires, historiques par code budgétaire, par région). Les xlsx contiennent des **formules** (`ArrayFormula`, `SUMIF`) dont certaines valeurs mises en cache sont lisibles et d'autres non (constaté : `Par grandes catégories` = 736 formules, `Sommaire` = `ArrayFormula`) — il faudra soit lire les valeurs calculées (`openpyxl data_only=True`, à vérifier que le cache existe), soit recalculer les formules triviales (sommes) à partir des feuilles sources.
2. **Changer de type de gabarit** : ce ne sont pas des formulaires page/ligne/colonne, mais des **tableaux croisés hiérarchiques** (lignes = programme > sous-programme ou RSS ; colonnes = mesures ou exercices). Le visualiseur actuel rend des « blocs de formulaire » ; il faut un second type de rendu (tableau hiérarchique repliable), ce qui est une évolution de `structurePage`/`rendre` dans `app.js`, pas une réécriture.

La vue temporelle (famille 1 est déjà « temporelle » : exercices en colonnes dans `historique.xlsx`) et la vue thématique (programmes comme thèmes) se déduisent naturellement du modèle générique. **Les deux périodes de nomenclature sont affichées séparément, avec une rupture de série signalée dans les vues temporelles, sans relier les programmes** (décision §8 — la forme des feuilles change à partir de 2016-2017, dernière période « avant » = 2015-2016). La page Démographie n'a pas d'équivalent direct ; le `$/usager` et l'inflation de `historique.xlsx` en tiennent lieu partiellement.

### Famille 2 — AS-484, déficience physique (priorité 2)

Très faisable : c'est le **même schéma de données** que l'AS-485. `build_db.py:read_year` gère déjà les deux formats CSV (ancien `;` / nouveau `,`), `find_source` gère le ZIP, `decode`/`repair` gèrent cp1252/UTF-8 et le double encodage, `page_parts`/`page_code` normalisent les pages avec lettre (`09f` → `9f` — constaté dans le code pour AS-484). Restent à faire : un **constat préalable de la numérotation des pages** (inconnue pour ce formulaire — Samuel peut OCRiser une feuille par année, avant toute extraction de gabarits, §7 étape 4), puis paramétrer `extract_gabarits.py` (le jeton `"AS-485"` et les regex d'en-tête sont spécifiques — la mise en page du formulaire AS-484 est à vérifier PDF par PDF), créer les familles de gabarits du formulaire, lancer `build_equivalences.py`, et ajouter le jeu au menu (`build_accueil.py` : le commentaire dans `MENU` prévoit explicitement cette extension). La réforme de 2015 (CISSS/CIUSSS) est déjà modélisée (`etablissements.successeur`). Volume : ~18–19 rapports PDF/an à partir de 2020-2021 — `temps.js` charge **toutes** les années d'un coup ; **risque à vérifier lors de l'implémentation** (chargement paresseux si besoin — §8).

### Famille 3 — AS-485 (existant)

Déjà en production : aucune ingestion à prévoir. L'AS-485 sert de **patron** pour l'abstraction (`dataset.json`, modèle générique, §7 étapes 1–2) et de référence pour les gabarits de formulaire.

---

## 4. Ce qui est réutilisable tel quel

Constaté dans le code lu :

- **Chrome et navigation** : `build_accueil.py` (`MENU`, `menu()`, `menu_visualiseur()`, `menu.css`, lien licence « Données CC BY 4.0 · code MIT » dans le fil d'Ariane) — déjà conçu pour accueillir de nouvelles sections (commentaire dans `MENU`). `style.css` (classes `.barre`, `.choix`, `.feuille`, `.bloc`, `table.form`, `.v`, `.u`, `.notes`, `.avis`, `dialog`) est indépendant de l'AS-485.
- **Mécanique d'URL** : `lireURL()`/`urlEtat()`/`pushState`/`popstate` et « Copier le lien » dans `app.js`, `temps.js`, `demographie.js` — générique ; seuls les paramètres diffèrent (`annee/portee/id/page`, `vue/theme/serie/col`).
- **Export CSV** : `csv()` (séparateur `;`, BOM UTF-8, échappement), `telecharger()`, colonnes `unite`/`remarque` — générique.
- **« Citer »** : dialog + `citations()` (APA + BibTeX + URL stable + version git) — générique modulo le titre du formulaire (`FORM_NOM`).
- **Chargement des données** : `charger()` (insertion lazy de `<script src=\"data/…\">`), format `.js` pour fonctionner en `file://` — générique.
- **Agrégation** : sommes par portée dans `agreger`/`valeur`, moyennes pondérées et médianes pondérées (`combinerMoyennes` dans `app.js`, `combiner` dans `temps.js`, `poids_gabarit` dans `build_site.py`) — générique pour toute mesure non additive déclarée.
- **Ingestion AS** : `build_db.py` — `find_source` (CSV ou ZIP!membre), `read_year` (formats ancien/nouveau), `decode`/`repair`, `page_parts`/`page_code` (pages `4A`, `9f`, sous-pages `-0`, `-1`), tables `corrections`/`corrections_cellules` et vues `cellules*` — réutilisable tel quel pour l'AS-484.
- **Établissements et réforme 2015** : table `etablissements` avec `successeur` et règle par RSS, avis « successeur/prédécesseur » dans `app.js`/`temps.js` — réutilisable tel quel pour l'AS-484.
- **Gabarits et équivalences** : format `gabarits/<famille>.json` (pages/blocs/lignes/colonnes), `build_gabarits.py` (fusion multi-PDF, `nettoyer_entetes`), `couverture.py`, `build_equivalences.py` (appariement par libellés normalisés, `manuelles.csv`, séries) — réutilisable dès que des gabarits existent pour le formulaire AS-484 ; `extract_gabarits.py` doit être paramétré (jeton du formulaire, gabarits des en-têtes).
- **Unités** : `unites.py` (règles par motifs sur ligne/colonne/bloc/page) — le mécanisme est générique ; il manque une règle pour les montants (`$`) et les effectifs hors vocabulaire AS-485.
- **Validation/corrections** : patron `corrections/` gardé à part des sources + rapports (`rapport_controle.md`, `validation/RAPPORT.md`) — à reproduire par jeu.

---

## 5. Ce qu'il faut abstraire

### 5.1 Modèle de données générique

Un **jeu de données** (dataset) décrit par un `dataset.json`, contenant :

- `id`, `titre`, `source` (URL MSSS ou origine), `licence`, `contact` ;
- `periodes` : liste des exercices (ex. `2013-2014`…`2024-2025`), avec pour chacun le fichier source et son format ;
- `ruptures_de_serie` : ruptures signalées entre périodes (ex. changement de nomenclature des programmes entre 2015-2016 et 2016-2017 — décision §8) ; les périodes de part et d'autre d'une rupture sont affichées **séparément** dans les vues temporelles, **sans relier** les niveaux de la hiérarchie d'une période à l'autre ;
- `dimensions` : hiérarchies nommées, ex. `territoire` (Québec > RSS > établissement > installation) et `formulaire` (page > bloc > ligne) **ou** `tableau` (niveau 1 > niveau 2, ex. programme > sous-programme) ; chaque niveau a ses libellés et ses alias par période ;
- `mesures` : pour chaque combinaison, la `valeur`, l'`unite`, et le **type d'agrégation** (`somme`, `moyenne_ponderee`, `mediane_ponderee`, `taux_non_additif`, `ratio`) + la cellule de pondération éventuelle (mécanisme `poids` existant) ;
- `themes` : vues thématiques (équivalent de `themes.json`, par dataset) ;
- `equivalences` : appariements de cellules/niveaux d'une période à l'autre **au sein d'une même période de nomenclature** (mécanisme existant `equivalences/series.json`) ; à travers une rupture de série, aucun appariement n'est fait (décision §8) — une table de correspondance pourra s'ajouter plus tard, dans un fichier à part, si une source la documente ;
- `corrections` : chemin vers les corrections gardées à part ;
- `vues` : quelles pages du site sont actives (formulaire, tableau, temporelle/thématique, démographique) et leurs paramètres par défaut.

### 5.2 `dataset.json` — exemple (famille 1, Contours financiers SAD)

```json
{
  "id": "contours-sad",
  "titre": "Contours financiers — Services à domicile par programme et par région",
  "source": "URL de la publication MSSS à compléter (dossier Contours financiers/)",
  "licence_donnees": "fichiers MSSS, conditions du MSSS ; transformation CC BY 4.0 (Samuel Ragot)",
  "periodes": [
    {"exercice": "2024-2025",
     "fichiers": ["Contours financiers/2024-2025/depenses-services-a-domicile-par-programme-et-par-region-2425.xlsx"],
     "format": "xlsx-matrice"}
  ],
  "ruptures_de_serie": [
    {"entre": "2015-2016", "apres": "2016-2017",
     "motif": "forme des feuilles et nomenclature des programmes changent à partir de 2016-2017 (constaté dans les inventaires) ; périodes affichées séparément avec rupture de série signalée, sans relier les programmes (décision §8) ; table de correspondance éventuelle plus tard, dans un fichier à part, si une source la documente"}
  ],
  "dimensions": [
    {"id": "territoire", "niveaux": ["quebec", "rss", "ca"], "libelles": "rss 01–18 + TOTAL QUÉBEC ; centres d'activités (pas de niveau établissement — décision §8)"},
    {"id": "programme", "niveaux": ["programme"], "nomenclature_par_periode": {
      "2013-2014 à 2015-2016": ["Services généraux", "Déficience physique", "DI et TSA", "Soutien à l'autonomie des PA", "Santé mentale"],
      "2016-2017 et après": ["Services généraux", "Santé physique", "Santé mentale", "Santé publique", "Soutien à l'autonomie des PA", "DI et TSA", "Déficience physique"]
    },
    "correspondance_avant_apres_2016-2017": "aucune — deux périodes affichées séparément (décision §8)"},
    {"id": "mesure", "niveaux": ["mesure"], "libelles": ["Sous-total services", "Activités de soutien", "Total services et soutien", "Organismes communautaires", "Grand total"]}
  ],
  "mesures": [
    {"id": "montant", "unite": "$", "agregation": "somme", "monnaie": "courant (confirmé — décision §8)"}
  ],
  "themes": [{"id": "par-programme", "titre": "Dépenses SAD par programme", "dimension": "programme"}],
  "corrections": "explorer/corrections/",
  "vues": {"formulaire": false, "tableau": true, "temporelle": true, "rupture_de_serie_signalee": true, "demographique": false}
}
```

### 5.3 Séparation gabarit de formulaire vs tableau hiérarchique

Deux types de gabarits, un seul moteur de rendu :

- **Type `formulaire`** (AS-485 et AS-484) : pages → blocs → lignes × colonnes, avec libellés extraits des PDF (`extract_gabarits.py`) ; identifiant de cellule `page:ligne.colonne` ; séries par appariement de libellés (existant).
- **Type `tableau`** (famille 1) : lignes hiérarchiques (programme > sous-programme, ou RSS) × colonnes (mesures ou exercices) ; pas de page/ligne/colonne ; les « équivalences » portent sur les **niveaux de la hiérarchie** au sein d'une même période de nomenclature, **jamais à travers une rupture de série** (décision §8). Le rendu est un tableau repliable avec totaux, unités par colonne, export CSV — proche de ce que `app.js` fait déjà pour un bloc.

Le site aurait alors une registry de datasets (`window.SITE.datasets` au lieu d'un `window.AS485` unique), chaque dataset choisissant ses vues.

---

## 6. Difficultés

1. **Changement de forme des feuilles et de nomenclature des programmes à partir de 2016-2017** (constaté dans les inventaires) : `Depenses_SAD.xlsx` 2013-2014…2015-2016 a des blocs-lignes par programme (`SERVICES GÉNÉRAUX`, `DÉFICIENCE PHYSIQUE`, `DI ET TSA`, `SOUTIEN À L'AUTONOMIE DES PA`, `SANTÉ MENTALE`) × 5 mesures en colonnes, tandis que 2016-2017…2022-2023 a 7 programmes **en colonnes** (`Services généraux`, `Santé physique`, `Santé mentale`, `Santé publique`, `Soutien à l'autonomie des PA`, `DI et TSA`, `Déficience physique`) × RSS en lignes. `Santé publique` vaut 0 partout (vide en 2021-2022). La dernière période « avant » est **2015-2016**. **Décision tranchée (§8, décision 2)** : Samuel ne connaît pas la correspondance des programmes avant/après 2016-2017 (il pense que les nouveaux postes viennent d'autres postes, sans certitude) — les **deux périodes sont affichées séparément, avec une rupture de série signalée dans les vues temporelles, sans relier les programmes** ; une table de correspondance pourra s'ajouter plus tard, **dans un fichier à part**, si une source la documente. Même sujet dans `historique.xlsx` (`Type 1`/`Type 2` vs codes budgétaires du Manuel de gestion financière).
2. **Réorganisation de 2015 des établissements** : déjà gérée pour les formulaires AS (`successeur` CISSS/CIUSSS dans `build_db.py`), donc pour l'AS-484 ; les Contours financiers sont au niveau **région / centre d'activités uniquement** (décision Samuel §8 : pas de niveau établissement attendu — piste retirée). Note en pied de `historique_par_region.xlsx` sur la RSS 16 Montérégie et le CSSS La Pommeraie « jusque 2014 » (texte tronqué — à vérifier).
3. **Dollars courants vs constants** : confirmé (décision Samuel §8) — **dollars courants partout dans les sources brutes** (`Depenses_SAD.xlsx` avec centimes, sauf `Depenses SAD22-23` dont le GRAND TOTAL est arrondi à l'entier ; `historique.xlsx` donne l'inflation Canada mais ne calcule aucune série en $ constants). La monnaie sera déclarée par mesure dans `dataset.json`. Une vue « $ constants » reste une **étape optionnelle du plan** (§7, étape 7) : c'est une **donnée dérivée**, jamais présente dans les données publiées brutes, avec **indice et année de base documentés** (déflation par l'inflation constatée).
4. **Gabarits qui changent selon l'année** : 5 familles pour l'AS-485 (refonte de 2013-2014 avec seulement 3 % de cellules appariées — constaté dans `equivalences/RAPPORT.md`) ; pour l'AS-484, la numérotation des pages d'un exercice à l'autre est **inconnue** : une étape de constat (Samuel peut OCRiser une feuille par année) est prévue au plan **avant** l'extraction des gabarits (§7, étape 4 — décision §8). AS-484 a des codes de page avec lettre (`09f`).
5. **Formats hétérogènes** (constaté) : CSV ancien (`;`) / nouveau (`,`), ZIP contenant un CSV, encodages cp1252/UTF-8 avec double encodage à réparer (`decode`/`repair` existants), noms de fichiers de Contours très irréguliers (casse, `(1)`, préfixes `01-`…`07-`).
6. **Formules dans les xlsx** : `Par grandes catégories` (736 `SUMIF`) et `Sommaire` (`ArrayFormula`). Les valeurs en cache se lisent avec `openpyxl data_only=True` (vérifié sur un échantillon à la relecture) ; leur fraîcheur par rapport aux formules reste à vérifier.
7. **Valeurs manquantes et zéros** : zéros omis en 2024-2025 (AS-485, géré par `zeros_omis`), cellules ambiguës (doublons 2023-2024, gérées par `ambigu`), `N/A` dans `historique.xlsx`, valeurs négatives en 2023-2024, cellules vides pour les codes budgétaires créés tardivement.
8. **Unités** : le mécanisme existe (`unites.py`), mais le vocabulaire est celui de l'AS-485 (usagers, jours, HPS, %, présences) ; il faut ajouter `$`, `personnes`, etc., et décider de l'affichage des % (taux non additifs — géré) et des ratios ($/usager).
9. **Volume** : AS-484 compte ~18–19 rapports PDF/an à partir de 2020-2021 ; `temps.js` charge toutes les années d'un coup — **risque à vérifier lors de l'implémentation** : chargement paresseux si besoin (§8).

---

## 7. Plan par étapes (effort relatif S/M/L)

| # | Étape | Effort | Notes |
|---|---|---|---|
| 1 | Introduire `dataset.json` + registry de datasets (`window.SITE`), généraliser `meta.js`, le nommage des exports et `FORM_NOM` ; ajouter les nouvelles entrées au `MENU` de `build_accueil.py` | **S** | Chrome déjà commun (constaté §4) |
| 2 | Modèle de données générique (jeu/période/dimension/mesure/unité/source/corrections), y compris la déclaration des **ruptures de série** entre périodes | **M** | Décision §8 (décision 2) |
| 3 | Deuxième type de gabarit « tableau hiérarchique » (rendu + export + équivalences sur les niveaux de hiérarchie, au sein d'une même période de nomenclature) | **M** | Réutilise `structurePage`/export d'`app.js` |
| 4 | AS-484, **constat préalable** : Samuel OCRise une feuille par année afin de constater la numérotation des pages **avant** l'extraction des gabarits | **S–M** | Décision §8 |
| 5 | AS-484, extraction : ingérer avec le loader existant (formats déjà gérés), gabarits via `extract_gabarits.py` paramétré, équivalences, thèmes, ajout au menu | **M** | |
| 6 | Famille 1 : lire les 4 xlsx/an des Contours (valeurs en cache ou sommes recalculées), normaliser en observations (exercice × programme × RSS/CA × mesure × $) ; **afficher les deux périodes séparément avec une rupture de série signalée** (avant = 2015-2016 au plus tard, à partir de 2016-2017), sans relier les programmes (décision §8) ; importer les 3 xlsx de Samuel (hors Git, §8) comme jeux dérivés (historique par code budgétaire, par région, sommaire) liés au Manuel de gestion financière (codes budgétaires) | **L** | Rupture de forme/nomenclature et formules (§6.1, §6.6) |
| 7 | Vue « $ constants » **optionnelle** : donnée dérivée (déflation par l'inflation de `historique.xlsx`), jamais dans les données publiées brutes, indice et année de base documentés ; déclaration monnaie/unité par mesure + règle `$` dans `unites.py` | **S–M** | Décision §8 |
| 8 | Vues temporelles/thématiques génériques par dataset (thèmes déclarés dans `dataset.json`), **avec la rupture de série signalée dans les vues temporelles** entre les deux périodes de nomenclature ; clic valeur → série, comme aujourd'hui | **M** | `temps.js` déjà proche ; chargement paresseux si besoin — risque à vérifier lors de l'implémentation (§6.9, §8) |
| 9 | Page démographique/prévalence générique (pour AS-484) : source de population externe déclarée par territoire (ISQ régions administratives existant) | **S–M** | `build_demographie.py` + `population.js` comme patron ; populations de référence pour l'AS-484 : risque à vérifier lors de l'implémentation (§8) |
| 10 | Corrections et validation par jeu — **toujours dans des fichiers à part, pour tous les jeux** (décision §8) — sans jamais toucher aux sources | **M** | Patron `corrections/` + rapports |

Ordre conseillé : 1 → 2 → 3 → 6 (famille 1, priorité 1) en parallèle de 4 → 5 (AS-484) → 7 → 8 → 9 → 10. AS-478, AS-480, AS-481, les Comptes de la santé et les jeux hors MSSS restent en archive brute (annexe « Hors périmètre »).

---

## 8. Décisions et questions restantes

Réponses de Samuel, intégrées dans tout le document (résumé §0, faisabilité §3, modèle/format §5, difficultés §6, plan §7) :

**Décisions prises**

1. **Périmètre recentré** : retenus = (a) les dépenses par programmes des Contours financiers, (b) l'AS-485 (existant), (c) l'AS-484 — seul gabarit AS en déficience physique d'après `README.md` à la racine. AS-478, AS-480, AS-481, les Comptes de la santé et les jeux hors MSSS restent en **archive brute** : déplacés dans l'annexe « Hors périmètre (archive brute) » et retirés du plan actif (§7), y compris les décisions sur AS480 et AS481 et la vue de lecture des Comptes de la santé (conservées dans l'annexe, pour mémoire) (§0, §2.2, §2.3, §3, §7).
2. **Correspondance des programmes avant/après 2016-2017 tranchée (question 4)** : Samuel ne connaît pas la correspondance (il pense que les nouveaux postes viennent d'autres postes, sans certitude). **Les deux périodes sont affichées séparément, avec une rupture de série signalée dans les vues temporelles, sans relier les programmes.** Les inventaires précisent que la forme des feuilles de `Depenses_SAD.xlsx` change à partir de la feuille 2016-2017 ; la dernière période « avant » est 2015-2016. Une table de correspondance pourra s'ajouter plus tard, **dans un fichier à part**, si une source la documente (§2.1, §5.1, §5.2, §6.1, §7 étapes 2, 6 et 8).
3. **Les trois xlsx de Samuel ne sont pas versionnés** : ils restent hors Git (§0, §2.1, §7 étape 6).
4. **Pas de niveau établissement** dans les Contours financiers : région / centre d'activités seulement ; la piste « établissement » est retirée (§2.1, §2.2, §5.2, §6.2).
5. **Dollars courants partout dans les sources brutes**. Une étape **optionnelle** du plan (§7, étape 7) calculera des dollars constants : donnée **dérivée**, jamais dans les données publiées brutes, avec **indice et année de base documentés** (§2.1, §5.2, §6.3).
6. **Constat préalable pour l'AS-484** : la numérotation des pages d'un exercice à l'autre est inconnue ; Samuel peut OCRiser une feuille par année ; étape de constat prévue au plan **avant** l'extraction des gabarits (§3, §6.4, §7 étape 4).
7. **Corrections toujours dans des fichiers à part, pour tous les jeux** (§0, §7 étape 10).

**Questions restantes (ouvertes)**

- Aucune sur la correspondance des programmes avant/après 2016-2017 : la question 4 est **tranchée** (décision 2 ci-dessus).

**Risques à vérifier lors de l'implémentation**

- Volume AS-484 (~18–19 rapports PDF/an à partir de 2020-2021) : chargement paresseux si besoin (§6.9, §7 étape 8).
- Populations de référence pour la prévalence pour l'AS-484 (§7, étape 9).

---

## Annexe — Hors périmètre (archive brute)

Décision Samuel (§8, décision 1) : tout ce qui suit est **hors périmètre** — conservé ici en archive brute, retiré du plan actif (§7) et du résumé (§0). Les décisions antérieures concernant ces jeux y sont conservées **pour mémoire**.

### A.1 AS-478, AS-480, AS-481 (inventaire : `_inventaire/AS478.txt`, `AS480.txt`, `AS481.txt`)

Même patron que `AS485/` : un sous-dossier par exercice, une « BD » (CSV, ou ZIP contenant un CSV, ou — tôt — xls/xlsx/PDF) + les rapports PDF par établissement + le formulaire + les explications.

| Dossier | Exercices | BD constatée | Particularités constatées |
|---|---|---|---|
| `AS478/` | 2010-2011…2025-2026 | 2010-2013 : zip ; 2013-2015 : zip ; 2015-2018 : zip ; 2018-2019…2024-2025 et 2025-2026 : **CSV** | Formulaire en `.xls` (2010-2013) puis PDF. Dès 2018-2019, ~95–105 PDF d'établissements par an. CSV au schéma « nouveau » avec colonne `Statut` ; sous-pages explicites `P02-0…`, `P02-1…` à partir de 2021-2022. |
| `AS480/` | `2010-2111` (sic)…2025-2026 | xls/xlsx tôt, puis zips, puis **2 CSV par an** à partir de 2018-2019 (`AS480G_BD_…`, `AS480A_BD_…`) | **Deux rapports** (AS480G général, AS480A peuples autochtones) : colonne `Rapport` + `Statut`, `ModFin`, `Missions` (ex. `CPEJ-CLSC-CH-CHSLD-CR`) ; ces 3 colonnes disparaissent des CSV à partir de 2019-2020 (à vérifier). ~32–34 PDF/an à partir de 2020-2021. |
| `AS481/` | 2010-2011…2024-2025 | 2010-2011 : **BD en PDF uniquement** ; 2011-2013 : CSV « ancien » (`;`, `PeriodeFinanciere`, + `Classe`/`nomClasse`/`Groupe`/`GroupeDesc`) ; 2013-2018 : zip ; 2018-2019+ : CSV | Installations présentes (`NoInstallation` 51218501…). ~18–19 PDF/an à partir de 2020-2021. |

**Décisions conservées pour mémoire** (si ces formulaires sont repris un jour) :

- **AS480** : un seul jeu si les gabarits G et A sont similaires, deux jeux sinon ; étape de comparaison des gabarits prévue alors.
- **AS481 2010-2011** (BD en PDF uniquement) : Samuel fera l'OCR lui-même avec Mistral — hors plan.
- **Numérotation des pages d'AS478/480/481 inconnue** : si repris, le constat préalable (OCR d'une feuille par année, comme pour l'AS-484, §7 étape 4) s'appliquerait avant l'extraction des gabarits.
- Volume AS478 (~100 établissements × 16 exercices) : `temps.js` charge toutes les années d'un coup — chargement paresseux à prévoir si repris.

### A.2 Comptes de la santé (`_inventaire/Comptes_de_la_santé.txt`)

- 16 PDF aux fenêtres glissantes de quatre millésimes dans les noms (`Comptes-08-09-10-11.pdf` … `Comptes-23-24-25-26.pdf`) ; le sens exact (années ou exercices, réels ou prévus) est à vérifier dans les PDF. PDF uniquement dans ce dossier.

**Décision conservée pour mémoire** : simple **vue de lecture** des PDF, pas d'extraction ; `valeurs_pdf.py` existe pour l'AS-485 (OCR Tesseract en cache pour 2022-2023) mais n'est pas requis pour cette vue. Niveau Québec (à vérifier).

### A.3 Jeux hors MSSS compilés par Samuel (ex. éducation) : sur la glace

Décision Samuel (§8) : cette famille est **mise sur la glace** — hors périmètre, retirée du plan actif (§7) et du résumé (§0). Le format d'entrée proposé ci-dessous est conservé pour le jour où elle sera reprise.

**Format d'entrée proposé** (pour éviter un loader par jeu) : **un CSV long UTF-8 par jeu** (séparateur `;`), avec en-tête fixe :

```
jeu;periode;dimension1;dimension2;…;mesure;unite;valeur;source
education;2023-2024;quebec;;;eleves;personnes;7123456;...
```

- `jeu` = id du dataset ; `periode` = exercice ou année ; puis une colonne par dimension (vide si non applicable) ; `mesure` + `unite` + `valeur` ; `source` libre.
- Le loader générique aplatira ce CSV (et éventuellement un xlsx à une feuille) en observations normalisées, puis `dataset.json` déclarera les hiérarchies de dimensions, les thèmes et les équivalences de nomenclature d'une période à l'autre.
- Les corrections restent dans un CSV à part, jamais dans le fichier source (décision §8, pour tous les jeux).

---

## 9. Fichiers examinés

**Inventaire (extraits fournis, lus en entier) :** `_inventaire/AS478.txt`, `AS480.txt`, `AS481.txt`, `AS484.txt`, `AS485.txt`, `Comptes_de_la_santé.txt`, `Contours_financiers.txt`, `Depenses_SAD.txt` (303 lignes, lu en entier), `historique.txt`, `historique_par_region.txt`.

**Code et docs de l'explorateur (lus en entier sauf mention) :** `explorer/README.md`, `explorer/build_accueil.py`, `explorer/build_db.py`, `explorer/build_demographie.py`, `explorer/build_equivalences.py`, `explorer/build_gabarits.py`, `explorer/build_site.py`, `explorer/couverture.py`, `explorer/unites.py`, `explorer/themes.json`, `explorer/rapport_controle.md` (début, 60/110 lignes), `explorer/equivalences/RAPPORT.md`, `explorer/gabarits/COUVERTURE.md`, `explorer/gabarits/2015-2023.json` (échantillon, 120/3764 lignes), `explorer/extract_gabarits.py` (début, 120/341 lignes), `explorer/valider.py` (début, 60/143 lignes).

**Site (lus en entier sauf mention) :** `explorer/site/index.html`, `app.js`, `temps.html`, `temps.js`, `demographie.html`, `demographie.js`, `style.css` (début, 60/138 lignes). **Non lus** (listés seulement) : `explorer/site/verifier.js` et les gros fichiers de `explorer/site/data/` (`meta.js`, `2010-2011.js`…`2024-2025.js`, `gabarits/*.js`, `series.js`, `population.js`) — par consigne.

**Racine et dossiers (listings seulement) :** `README.md`, `MISE-A-JOUR.md`, `LICENCE-DONNEES.md`, `LICENSE` (non lu), listings de `explorer/`, `explorer/site/`, `explorer/site/data/`, `explorer/gabarits/`, `explorer/corrections/` (`2014-2015_pdf.csv`, `2023-2024_pdf.csv`, `valeurs.csv` — non lus), `explorer/demographie/` (`population_isq.csv` — non lu), `explorer/equivalences/`, `explorer/validation/`, `Contours financiers/` et sous-dossiers `2013-2014`, `2024-2025`, `AS485/`.

**Non lus (noms vus dans le listing de `explorer/`) :** `recuperer_2014_2015.py`, `recuperer_2023_2024.py`, `corriger_totaux.py`, `corriger_gabarits_2023_2025.py`, `valeurs_pdf.py`, `valider_pdf.py`, `valider_stats_xlsx.py`, `verifier_visualiseur.py` — leurs rôles sont documentés dans `explorer/README.md`.

**Relecture :** quelques faits (Comptes de la santé, nombre de fichiers des Contours, feuilles de `Depenses_SAD.xlsx`, valeurs en cache) ont été vérifiés ensuite directement sur les fichiers, en lecture seule.

**Sources MSSS/Samuel :** aucun CSV, PDF, xlsx ou xls source n'a été ouvert ni modifié ; seules les descriptions fournies dans `_inventaire/` ont été utilisées. Toute donnée citée ci-dessus vient de ces extraits et des fichiers du dépôt listés ci-dessus.

---

*Licences : ce document et toute transformation future des données sont sous CC BY 4.0 (© Samuel Ragot) ; le code sous MIT. Les fichiers du MSSS restent soumis aux conditions du MSSS et ne sont jamais modifiés ; les corrections de données restent gardées à part.*
