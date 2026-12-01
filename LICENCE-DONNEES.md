# Licence des données transformées

Les données transformées de ce dépôt sont mises à disposition sous la licence
**Creative Commons Attribution 4.0 International (CC BY 4.0)** :
<https://creativecommons.org/licenses/by/4.0/deed.fr> (texte juridique :
<https://creativecommons.org/licenses/by/4.0/legalcode.fr>).

© 2026 Samuel Ragot.

## Ce qui est couvert

Le travail de transformation des rapports AS-485 :

- les gabarits des pages du formulaire (`explorer/gabarits/`) ;
- les équivalences entre familles de formulaires et les thèmes (`explorer/equivalences/`, `explorer/themes.json`) ;
- les corrections, gardées à part des fichiers publiés (`explorer/corrections/`) ;
- les données exportées pour le visualiseur (`explorer/site/data/`) et la base SQLite produite par `explorer/build_db.py` ;
- les rapports de validation (`explorer/validation/`, `explorer/rapport_controle.md`) ;
- les fichiers CSV exportés depuis le visualiseur.

Le code (scripts et visualiseur) est sous licence MIT : voir [LICENSE](LICENSE).

## Ce qui n'est pas couvert

Les fichiers publiés par le ministère de la Santé et des Services sociaux du
Québec (bases de données CSV, rapports PDF et notes explicatives dans `AS485/`
et les autres dossiers de rapports) sont des copies fidèles de documents
publics. Ils restent soumis aux conditions du MSSS, et cette licence ne s'y
applique pas.

## Attribution

Toute réutilisation doit créditer les deux sources :

> Données : ministère de la Santé et des Services sociaux du Québec, rapports
> statistiques annuels AS-485. Transformation : Samuel Ragot, msss-stats-history
> (https://github.com/sragot/msss-stats-history), licence CC BY 4.0.

Indiquez aussi si vous avez modifié les données. Le bouton « Citer » du
visualiseur produit une référence complète pour chaque vue.
