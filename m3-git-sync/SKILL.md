---
type: SKILL
name: m3-git-sync
version: "1.0.0"
intent_hash: 0xM3_GIT_SYNC_SKILL_20261203
wal_reference: 0x243
stratum: L4-TOOLS
status: active
entity_type: m3-skill
description: |
  Commit atomique (max 3 fichiers) + push vers le remote approprié, avec
  vérification préalable du remote et de la branche (règle git-remote-safety).
inputs:
  - repo_path
  - files (array de chemins absolus)
  - commit_message
  - branch (optionnel, défaut: main)
  - remote (optionnel, défaut: origin)
outputs:
  - commit_sha
  - push_status (OK | FAILED)
  - remote_verified (bool)
constraints:
  - respect_bdcp: true
  - local_execution_only: true
  - pwsh_version: 7
  - atomic_commit_max_files: 3
  - remote_verification_required: true
anti_primitive: anti-git-sync (push sans vérification remote, commit avec >3 fichiers, force-push)
third_party: null
proof_ref: cybernetic-mapping-registry.yaml
---

# Skill m3-git-sync

## Rôle
Commit atomique (max 3 fichiers) + push vers le remote approprié, avec
vérification préalable du remote et de la branche (règle git-remote-safety).

## Entrée
- `repo_path` : chemin du dépôt git
- `files` : array de chemins absolus des fichiers à committer
- `commit_message` : message de commit (format conventional commits)
- `branch` : branche cible (optionnel, défaut: main)
- `remote` : nom du remote (optionnel, défaut: origin)

## Sortie
- `commit_sha` : SHA du commit créé
- `push_status` : OK | FAILED
- `remote_verified` : bool (remote vérifié avant push)

## Contraintes
- Respect BDCP : aucune requête réseau directe
- Exécution locale ENV2 uniquement (pwsh 7)
- Commit atomique (max 3 fichiers par commit)
- Pas de force-push
- Vérification du remote avant push

## Usage
```powershell
pwsh -NoProfile -WindowStyle Hidden -File m3-git-sync.ps1 `
  -RepoPath "D:\DO\WEB\TOOLS\L4-TOOLS\CTULU" `
  -Files @("cybernetic-mapping-registry.yaml", "PRD-MOC\PRD-MOC-M3-CUBES-TRANSPOSITION-CTULU.md") `
  -CommitMessage "feat(CTULU): add M3 template-compiler skill"
```
