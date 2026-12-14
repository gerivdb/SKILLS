---
name: git-state-synchronizer
description: >
  Maintient local/remote synchronisé sur toutes les branches (fetch, prune,
  cleanup). Détecte les branches ahead=0 (déjà dans main), orphelines et doublons.
version: "1.0.0"
status: active
layer: L4
intent_hash: 0xSKILL_GIT_STATE_SYNCHRONIZER_20261212
triggers:
  - "synchronisation état git"
  - "git state synchronizer"
  - "sync branches remote"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: remote
    description: "Nom du remote (défaut: origin)"
  - type: target_branch
    description: "Branche de référence (défaut: main)"
  - type: prune_remote
    description: "Supprimer les branches distantes obsolètes (vrai/faux, défaut faux)"
outputs:
  - type: sync_report
    description: "Rapport de synchronisation par branche (ahead, behind, track)"
  - type: ahead_zero_branches
    description: "Branches déjà dans main (ahead=0, à sauter)"
  - type: orphan_branches
    description: "Branches orphelines (sans upstream, sans PR)"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=sync-state)"
tools:
  - python
  - git
governance:
  adr: ADR-GOVERNANCE-GATE
  primitive: git-ahead-behind-audit
  primitive: git-dirty-state-check
  primitive: git-dax-proof-primitive
  citizen: git-push-sentinel
  citizen: git-sync-daemon
---
# Skill : Git State Synchronizer

## Description

Maintient le dépôt local synchronisé avec le remote : fetch, prune, et audit
de l'état ahead/behind de chaque branche. Détecte les branches déjà mergées
dans main (ahead=0), les branches orphelines et les doublons.

## When to use

- En début de session pour connaître l'état de toutes les branches.
- Avant d'orchestrer des merges PR (identifier les branches à traiter).
- Pour nettoyer les branches obsolètes et détecter les branches orphelines.

## Process

### ÉTAPE-1 — Vérifier dirty state (bloquant, sauf interception-log.txt)

### ÉTAPE-2 — Fetch et prune

```powershell
git fetch origin --prune
```

### ÉTAPE-3 — Audit ahead/behind par branche

```powershell
foreach ($b in (git branch --format='%(refname:short)')) {
    if ($b -in @('main','dev')) { continue }
    $ahead = (git rev-list --count origin/main..$b 2>$null).Trim()
    $behind = (git rev-list --count $b..origin/main 2>$null).Trim()
    $track = (git for-each-ref --format='%(upstream:short)' refs/heads/$b 2>$null).Trim()
    # Classer : ahead=0 → déjà dans main ; track vide → orpheline
}
```

### ÉTAPE-4 — Classer les branches

- `ahead=0` → branche déjà dans main → sauter, enregistrer preuve DAX action=skip
- `track vide` → branche orpheline → signaler pour réintégration ou suppression
- `ahead>0` → branche à traiter via le flux PR

### ÉTAPE-5 — Enregistrer preuve DAX

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
$hash = (Get-FileHash -LiteralPath "<rapport_sync>.txt" -Algorithm SHA256).Hash
python record_git_proof.py --repo <repo> --branch $(git branch --show-current) --action sync-state --sha256 $hash --timestamp-utc $ts --skill git-state-synchronizer --citizen git-push-sentinel --status ok --details '{"ahead_zero":N,"orphan":N,"total":N}'
```

## Usage

```powershell
skill-router.ps1 --skill git-state-synchronizer --repo SKILLS --prune-remote $false
```

## Anti-patterns

- Pousser sans avoir synchronisé local/remote (divergence non détectée).
- Traiter une branche already dans main (ahead=0) → double merge inutile.
- Ignorer les branches orphelines → branches mortes accumulées.

## References

- **Primitive** : `L0-CANON\RULES\primitives\git-ahead-behind-audit.yaml`
- **Primitive** : `L0-CANON\RULES\primitives\git-dirty-state-check.yaml`
- **Primitive** : `L0-CANON\RULES\primitives\git-dax-proof-primitive.yaml`
- **Citizen** : `citizens/git-sync-daemon/monitor.py`
- **Skill existant** : `git-pre-push-routine`
