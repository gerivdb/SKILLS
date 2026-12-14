# Plan : Régénération de stratum-index.json

## Contexte

`stratum-index.json` existe déjà à `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json` (189 dépôts, 2655 lignes). L'index doit être régénéré pour refléter l'état actuel des fichiers d'identité sur disque, notamment après les corrections apportées à PHOTON et KG-TEST (ajout de `strate`, `stratum`, `version` en racine).

Le script `strate-guard.py` lit cet index pour auditer les dépôts actifs. Un index stale produit des faux positifs/faux négatifs.

## Objectif

Régénérer `stratum-index.json` à partir de `known_repositories.yaml` (liste maîtresse des 8 sous-manifests `sot/`) + scan disque effectif de chaque `local_path` pour valider la présence et la conformité des clés canoniques (`strate`, `stratum`, `version`) dans le fichier d'identité (`.repo-identity.yaml` ou `REPO.yaml`).

## Choix de conception (confirmés)

| Point | Choix | Justification |
|-------|-------|---------------|
| Emplacement | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json` | Emplacement de l'index actuel, lu par `strate-guard.py` |
| Format | JSON avec enveloppe `{generated_at_utc, source, total_depots, conformes, non_conformes, index[]}` | Compatible avec l'index existant et les consommateurs |
| Sources | `known_repositories.yaml` + sous-manifests `sot/*.yaml` + scan disque de chaque `local_path` | Source maîtresse + validation effective sur disque |
| Champs | `name`, `repo`, `local_path`, `strate`, `stratum`, `version`, `status`, `entity_type`, `source_file`, `fichier_identite`, `conforme`, `raison` | Schéma existant, cohérent avec `strate-guard.py` |

## Étapes d'implémentation

### Étape 1 — Préparation et sauvegarde

1. Lire `known_repositories.yaml` pour identifier les 8 sous-manifests `sot/*.yaml`.
2. Lire chaque sous-manifest pour extraire la liste des dépôts (nom, repo, local_path, strate, stratum, status, entity_type, source_file).
3. Créer une sauvegarde de l'index actuel : `stratum-index.json.bak.<timestamp>`.

### Étape 2 — Scan disque de chaque dépôt

Pour chaque dépôt actif (status == "active") et chaque dépôt listé dans les sous-manifests :
1. Vérifier que `local_path` existe sur le disque (`Path.is_dir()`).
2. Rechercher le fichier d'identité : priorité à `fichier_identite` si renseigné, sinon tester `.repo-identity.yaml` puis `REPO.yaml`.
3. Lire le contenu du fichier d'identité.
4. Détecter `strate`, `stratum`, `version` en racine (indentation 0, pas de commentaire, pas d'imbrication).
5. Déterminer `conforme` :
   - `true` si `strate` ET `stratum` ET `version` présents en racine (ou dépôt dormant/absent avec raison).
   - `false` si l'une des clés manque en racine.
6. Renseigner `raison` : `null` si conforme, sinon description des clés manquantes ou "aucun fichier d'identité" ou "local_path absent du disque".

### Étape 3 — Construction de l'index JSON

1. Enveloppe :
   - `generated_at_utc` : ISO-8601 UTC au moment de la génération.
   - `source` : `"known_repositories.yaml + sous-manifests sot/ (via scan-identite-depots)"`.
   - `total_depots` : nombre total de dépôts indexés.
   - `conformes` : nombre de dépôts `conforme: true`.
   - `non_conformes` : nombre de dépôts `conforme: false`.
   - `index[]` : liste des entrées.
2. Chaque entrée avec les champs du schéma.

### Étape 4 — Validation de l'index généré

1. Valider le JSON (`json.load`).
2. Vérifier que PHOTON et KG-TEST figurent avec `conforme: true`, `stratum: "L4-TOOLS"`, `version: "1.0.0"`.
3. Vérifier que le nombre de dépôts correspond à la somme des `entry_count` des sous-manifests.
4. Relancer `strate-guard.py` : doit retourner **0 problème détecté**.

### Étape 5 — Nettoyage

1. Supprimer ou archiver les sauvegardes `.bak` temporaires si désiré (conserver au moins une pour traçabilité).

## Livrable

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json` régénéré.
- Sauvegarde `stratum-index.json.bak.<timestamp>`.

## Critères d'acceptation

- [ ] Le fichier JSON est valide (parse sans erreur).
- [ ] `total_depots` == somme des `entry_count` des 8 sous-manifests.
- [ ] PHOTON : `conforme: true`, `stratum: "L4-TOOLS"`, `version: "1.0.0"`.
- [ ] KG-TEST : `conforme: true`, `stratum: "L4-TOOLS"`, `version: "1.0.0"`.
- [ ] `strate-guard.py` retourne 0 problème.
- [ ] Aucune dérogation "immune" restante dans l'index.

## Risques

- Certains `local_path` peuvent pointer vers `C:\DevTools` (ex: DevTools) — le script doit gérer les chemins hors `D:\DO\WEB`.
- Certains dépôts sont `dormant` ou `archived` — ne pas les marquer non conformes pour absence de clés.
- Certains dépôts n'ont pas de fichier d'identité sur disque — renseigner `fichier_identite: null` et `conforme` selon le statut.
- L'encodage des chemins Windows (`\\` dans le JSON) doit être préservé.
