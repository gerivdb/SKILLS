# Plan — Classification des 30 entrées non committées et intégration du gate post-mortem

## Contexte
Repo cible : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` (`gerivdb/SKILLS`).
Branche actuelle : `main`, alignée sur `origin/main` (`0 ahead`, `0 behind`).
Working tree sale : `git status --porcelain` signale 81 entrées non committées dont 30 cibles prioritaires identifiées précédemment :
- lot D non qualifié
- `wal/induration.jsonl`
- 3 fichiers `*.bak`
- fichiers modifiés / untracked divers

Le script `scripts/post-mortem-verify-sync.ps1` a été corrigé et fonctionne : comptage exact, BOM UTF-8, statut `BLOQUÉ` si le working tree n'est pas propre.

Objectif du plan : classer définitivement les 30 entrées, relancer le gate, puis intégrer le gate comme obligatoire dans la routine de sync remote (`git-pre-push-routine\SKILL.md`).

## Contraintes et règles à respecter
- Aucun push direct sur `main`.
- Aucun `--no-verify`.
- Review/merge PR uniquement via API GitHub.
- Pas de suppression aveugle : chaque entrée classée doit être committée, stasher, ou maintenue en working tree avec justification.
- Explicit Path Compliance : chemins absolus, aucun chemin par défaut.
- Preuves matérielles obligatoires : hash SHA-256 + timestamp UTC pour chaque décision de classification.
- Script PowerShell : `powershell -NoProfile -ExecutionPolicy Bypass -File <chemin>` (pas de `pwsh -File` direct).
- Vérifier `git remote -v` et `git branch` avant toute mutation.

## Tâches planifiées

### 1. Préparation et vérification du contexte Git
1.1. Vérifier `git remote -v` (remote attendu : `gerivdb/SKILLS`).
1.2. Vérifier `git branch` (sur `main`).
1.3. Vérifier `git log origin/main --oneline -5` (pas d'écrasement distant).
1.4. Régénérer la liste complète des 81 entrées avec `git -c core.quotepath=false status --porcelain`.
1.5. Isoler les 30 entrées prioritaires (lot D, `wal/induration.jsonl`, 3 `*.bak`, autres fichiers modifiés/untracked).

### 2. Classification des 30 entrées
Pour chacune des 30 entrées, décider l'une des actions suivantes :
- **Commit qualifié Phase 8** : modification légitime à conserver, commit avec message conventional (`feat(...): ...`, `fix(...): ...`, `docs(...): ...`, etc.).
- **Stash** : travail en cours à préserver temporairement sans committer sur `main`.
- **Maintenir en working tree** : entrée non committée intentionnelle (fichier de travail temporaire, artefact non suivi accepté).

Consigner pour chaque entrée :
- Chemin absolu
- Statut Git (` M` / `??`)
- Décision (commit / stash / keep)
- Justification
- Hash SHA-256 du contenu avant/après décision
- Timestamp UTC

### 3. Exécution des décisions
3.1. Commiter les entrées classées "commit" par livrable atomique (max 3 fichiers par commit, message conventional).
3.2. Stasher les entrées classées "stash" avec message explicite.
3.3. Maintenir les entrées classées "keep" en working tree (aucun commit).
3.4. Vérifier `git status --short` après chaque groupe de modifications.

### 4. Relance du gate post-mortem
4.1. Exécuter `git fetch origin`.
4.2. Exécuter `powershell -NoProfile -ExecutionPolicy Bypass -File "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\scripts\post-mortem-verify-sync.ps1" -Repo "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS" -ExpectedDirty <nombre_restant>`.
4.3. Confirmer : `ahead=0`, `behind=0`, working tree propre ou nombre d'entrées restantes attendu, statut final.

### 5. Intégration du gate dans git-pre-push-routine
5.1. Lire `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\git-pre-push-routine\SKILL.md`.
5.2. Ajouter l'étape obligatoire : exécution de `post-mortem-verify-sync.ps1` avant tout push remote.
5.3. Déclarer que le gate doit retourner `exit 0` avant tout push ; sinon bloquer.
5.4. Committer la mise à jour du SKILL.md.

### 5. Preuves et clôture
- Journaliser chaque décision dans le plan (ou fichier de preuves associé) avec SHA-256 + timestamp UTC.
- Rapport final : nombre d'entrées classées, commits créés, stashes créés, entrées maintenues, statut du gate.

## Critères d'acceptation
- Les 30 entrées prioritaires ont une décision documentée (commit / stash / keep).
- Aucun push direct sur `main` n'a été effectué.
- `post-mortem-verify-sync.ps1` retourne `exit 0` ou un statut bloquant documenté avec le nombre d'entrées restantes attendu.
- `git-pre-push-routine\SKILL.md` contient l'étape obligatoire du gate post-mortem.
- Preuves matérielles (SHA-256 + timestamp UTC) produites pour chaque classification.

## Risques
- Nombre d'entrées réel différent de 30 après nettoyage partiel : ajuster `-ExpectedDirty` dynamiquement.
- Conflits lors du commit des fichiers `.bak` ou plans : inspecter avant commit, ne pas forcer.
- Artefacts de build (`target/`, `__pycache__`, `.db-wal`) : décider s'ils sont exclus (gitignore) ou maintenus.

## Plan file
`D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797284426904-post-mortem-gate-classification.md`
