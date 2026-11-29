# Plan de mise à jour automatique (non construit — spécification)

## Objectif

Un agent planifié (mensuel) qui vérifie si le MSSS a publié une nouvelle
année ou un fichier mis à jour pour un des 5 formulaires suivis, télécharge
les fichiers changés, les ajoute à ce dépôt, committe, pousse et merge sans
revue humaine — ce dépôt est un simple miroir, pas une publication.

## Page maîtresse à surveiller

<https://www.quebec.ca/sante/systeme-et-services-de-sante/organisation-des-services/donnees-systeme-sante-quebecois-services/rapports-statistiques-annuels>

Cette page liste, pour chaque formulaire, les années disponibles avec un
lien vers une fiche de publication :

| Formulaire | Sujet | Dossier local |
|---|---|---|
| AS-478 | CH, CHSLD, CLSC | `AS478/` |
| AS-480 | Protection/réadaptation jeunesse | `AS480/` |
| AS-481 | Centres de réadaptation en dépendance | `AS481/` |
| AS-484 | Centres de réadaptation en déficience physique | `AS484/` |
| AS-485 | Centres de réadaptation en déficience intellectuelle/TSA | `AS485/` |

La page ne liste que 2020-2021 à aujourd'hui ; les années plus anciennes
(2010-2020, déjà dans ce dépôt) ne sont probablement plus mises à jour et
n'ont pas besoin d'être vérifiées par l'agent.

## Pattern des fiches et fichiers (confirmé pour AS-485 2024-2025)

Chaque année d'un formulaire a une fiche à
`https://publications.msss.gouv.qc.ca/msss/document-NNNNNN/` (ex.
`document-003926` pour AS-485 2024-2025 — l'ID n'est pas prévisible, il faut
suivre le lien depuis la page maîtresse, pas le deviner).

Sur la fiche :
- Un lien "Base de données" ou "Base de données préliminaire (DATE)" vers un
  CSV à une URL stable :
  `https://publications.msss.gouv.qc.ca/msss/fichiers/statistiques/rapports-stats-annuels/<FORMULAIRE>/<année>/<nom-du-fichier>.csv`
  (ex. `AS485/2024-2025/AS485_BD_2024_2025.csv`).
- Des liens PDF par établissement, un par région/établissement.
- La mention "préliminaire" + sa date disparaît une fois l'exercice finalisé
  (le nom de fichier et/ou la date entre parenthèses change) — c'est le
  signal qu'il faut retélécharger même si l'année est déjà présente ici.

Le dossier `/msss/fichiers/statistiques/rapports-stats-annuels/<FORMULAIRE>/<année>/`
répond 403 en navigation directe (pas de liste de répertoire) : il faut
passer par la fiche de publication pour obtenir les vrais noms de fichiers,
pas essayer de deviner des URLs.

## Logique de mise à jour proposée

1. Charger la page maîtresse, extraire pour chacun des 5 formulaires la
   liste des années et le lien de fiche le plus récent.
2. Pour chaque année : si le dossier local `<FORMULAIRE>/<année>/` n'existe
   pas, ou si le fichier CSV téléchargé diffère (taille/hash) de celui déjà
   présent, télécharger le CSV + les PDF listés sur la fiche.
3. Committer avec un message indiquant la date de la donnée MSSS (ex. "AS-485
   2024-2025 : mise à jour depuis la version préliminaire du 2025-08-25 vers
   la version finale") plutôt qu'un message générique.
4. Push + merge direct (pas de PR à faire approuver) — miroir, pas publication.
5. Si `info-plateaux-qc` a une PR ouverte qui dépend d'une de ces données
   (ex. `as485_integration_travail.csv`), signaler le changement là-bas
   plutôt que de la régénérer automatiquement — cette régénération reste un
   geste humain (ou un agent séparé, explicitement demandé), parce que
   `info-plateaux-qc` sert une publication scientifique.

## À vérifier avant de construire

- Confirmer que le même pattern (fiche → lien CSV stable) s'applique aux 4
  autres formulaires (AS-478/480/481/484) — vérifié seulement pour AS-485
  jusqu'ici.
- Décider où tourne l'agent planifié (routine cloud planifiée vs tâche cron
  locale) et avec quels identifiants/accès pour push sur GitHub.
