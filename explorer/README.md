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
