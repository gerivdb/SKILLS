---
name: git-merge-conflict-resolver-auto
description: >
  Résolution automatique des conflits de merge par stratégie déclarée.
  Chaque pattern de fichier est associé à une stratégie : ours, theirs, ou manuel.
  Variante automatisée de git-pr-conflict-resolver.
version: "1.0.0"
status: active
layer: L4
intent_hash: 0xSKILL_GIT_MERGE_CONFLICT_RESOLVER_AUTO_20261212
triggers:
  - "résolution auto conflits"
  - "git merge conflict resolver auto"
  - "résoudre conflits merge"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: strategy_file
    description: "Fichier déclarant les stratégies par pattern (regex → ours/theirs/manuel)"
  - type: conflict_files
    description: "Liste des fichiers en conflit (optionnel, détection auto si omis)"
outputs:
  - type: resolved_files
    description: "Fichiers résolus avec la stratégie appliquée"
  - type: manual_files
    description: "Fichiers nécessitant une résolution manuelle (stratégie 'manuel')"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=merge, résolution conflits)"
tools:
  - python
  - git
governance:
  adr: ADR-GOVERNANCE-GATE
  primitive: git-conflict-strategy-primitive
  primitive: git-branch-merge-primitive
  primitive: git-dax-proof-primitive
  citizen: git-push-sentinel
---
# Skill : Git Merge Conflict Resolver Auto

## Description

Résolution automatique des conflits de merge git selon une stratégie déclarée
par pattern de fichier. Les fichiers marqués 'ours' ou 'theirs' sont résolus
automatiquement ; ceux marqués 'manuel' sont listés pour intervention humaine.

## When to use

- Après un `git merge origin/main` qui produit des conflits.
- Pour éviter la résolution manuelle répétitive sur les mêmes fichiers
  (`.githooks/*`, `MANIFEST.json`, `REGISTRY.yaml`, `vsx-packager/SKILL.md`).
- Quand le même pattern de conflit apparaît sur plusieurs branches.

## Process

### ÉTAPE-1 — Détecter les fichiers en conflit

```powershell
$conflicts = git status --short | Where-Object { $_ -match '^UU|^AA|^DU|^UD' }
```

### ÉTAPE-2 — Charger la stratégie déclarée

Fichier YAML de stratégies :
```yaml
strategies:
  - pattern: "\.githooks/.*"
    strategy: ours
  - pattern: "MANIFEST\.json"
    strategy: theirs
  - pattern: "REGISTRY\.yaml"
    strategy: theirs
  - pattern: "vsx-packager/SKILL\.md"
    strategy: ours
  - pattern: ".*"
    strategy: manuel
```

### ÉTAPE-3 — Appliquer la stratégie par fichier

Pour chaque fichier en conflit :
- `ours` → `git checkout --ours <fichier>` puis `git add <fichier>`
- `theirs` → `git checkout --theirs <fichier>` puis `git add <fichier>`
- `manuel` → lister le fichier, ne pas le résoudre automatiquement

### ÉTAPE-4 — Vérifier qu'aucun conflit ne reste

```powershell
$remaining = git status --short | Where-Object { $_ -match '^UU' }
if ($remaining) {
    Write-Output "Conflits non résolus (manuel) : $remaining"
    exit 0  # attend intervention humaine
}
```

### ÉTAPE-5 — Enregistrer preuve DAX

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
$hash = <SHA-256 du contenu résolu + stratégies appliquées>
python record_git_proof.py --repo <repo> --branch <branche> --action merge --sha256 $hash --timestamp-utc $ts --skill git-merge-conflict-resolver-auto --citizen git-push-sentinel --status ok --details '{"resolved_files":[...],"manual_files":[...]}'
```

## Usage

```powershell
skill-router.ps1 --skill git-merge-conflict-resolver-auto --repo SKILLS --strategy-file strategies.yaml
```

## Anti-patterns

- Résoudre tous les conflits avec 'ours' sans distinguer les patterns.
- Commiter avec des conflits non résolus restants.
- Oublier l'enregistrement de preuve DAX après résolution.

## References

- **Primitive** : `L0-CANON\RULES\primitives\git-conflict-strategy-primitive.yaml`
- **Primitive** : `L0-CANON\RULES\primitives\git-branch-merge-primitive.yaml`
- **Skill existant** : `git-pr-conflict-resolver` (version manuelle)
