# Équivalences entre familles de formulaires

Produit par `explorer/build_equivalences.py`. Une cellule appariée continue la série de la cellule équivalente de la famille précédente.

| Passage | Cellules appariées | Cellules de la famille | Taux |
|---|---:|---:|---:|
| 2010-2011 → 2011-2013 | 2669 | 2833 | 94% |
| 2011-2013 → 2013-2015 | 130 | 4508 | 3% |
| 2013-2015 → 2015-2023 | 3704 | 4054 | 91% |
| 2015-2023 → 2023-2025 | 1907 | 2444 | 78% |

## Continuité

Pour 3300 cellules appariées de comptage (sans moyennes, médianes, durées ni taux) dont le total québécois atteint 30, le total du premier exercice de la nouvelle famille reste à moins d'un facteur 3 de celui du dernier exercice de la précédente dans 3066 cas (93%). Les 234 autres sont dans `ruptures.csv` : changements de définition (par exemple les jours de présence de la page 14 en 2015-2016), vraies variations, ou appariements à revoir. Une correction se fait dans `manuelles.csv`.
