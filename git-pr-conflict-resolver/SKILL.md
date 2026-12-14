---
name: git-pr-conflict-resolver
description: >
  Assister à la résolution de conflits un par un sur une branche feature
  (avant push), en mergant origin/main dans la feature et en choisissant une
  stratégie par fichier (ours / theirs / manuel).
version: "1.0.0"
status: active
layer: L0
intent_hash: 0xSKILL_GIT_PR_CONFLICT_RESOLVER_20261211
triggers:
  - "resolver conflit"
  - "resolve conflict"
  - "git-pr-conflict-resolver"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: branch_name
    description: "Nom de la branche feature sur laquelle résoudre les conflits"
  - type: target_branch
    description: "Branche cible (défaut: main)"
  - type: strategy_file
    description: "Fichier Y déclarant les stratégies par pattern (regex → ours/theirs/manuel)"
outputs:
  - type: conflicts_resolved
    description: "Nombre de conflits résolus"
  - type: files_resolved
    description: "Liste des fichiers résolus avec stratégie appliquée"
  - type: manual_files
    description: "Fichiers nécessitant une résolution manuelle (stratégie 'manuel')"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=merge, résolution de conflits)"
tools:
  - powershell
  - git
governance:
  adr: ADR-GIT-UPSTREAM-REMEDIATION
  design: git-branch-lifecycle
  design: git-upstream-remediation
  primitive: git-conflict-strategy-primitive
  primitive: git-dax-proof-primitive
  citizen: git-push-sentinel
---
# Skill : Git PR Conflict Resolver

## Description

Assister à la résolution de conflits sur une branche feature (avant push). Le processus merge `origin/main` dans la feature, liste les fichiers en conflit, et applique une stratégie déclarée par pattern de fichier (ours, theirs, ou manuel). Varianten automatisée : `git-merge-conflict-resolver-auto`.

## When to use

- Quand `git merge origin/main` sur une branche feature produit des conflits.
- Avant d'ouvrir une PR, pour s'assurer que la feature est intégrable sur `main`.
- Pour résoudre les conflits selon des stratégies déclarées par pattern de fichier, de manière traçable.

## Process

### ÉTAPE-1 — Checkout de la branche feature

```powershell
git checkout <branch_name>
```

### ÉTAPE-2 — Fetch origin

```powershell
git fetch origin
```

### ÉTAPE-3 — Merger origin/main dans la feature

```powershell
git merge origin/main
# Si des conflits apparaissent, continuer à l'étape 4
```

### ÉTAPE-4 — Lister les fichiers en conflit

```powershell
$conflicts = git diff --name-only --diff-filter=U
$conflicts | ForEach-Object { Write-Output "Conflit: $_" }
```

### ÉTAPE-5 — Charger la stratégie déclarée par pattern de fichier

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

### ÉTAPE-6 — Résoudre chaque conflit selon la stratégie déclarée

Pour chaque fichier en conflit, appliquer la stratégie correspondant à son pattern :

- **ours** : `git checkout --ours <fichier>` puis `git add <fichier>`
- **theirs** : `git checkout --theirs <fichier>` puis `git add <fichier>`
- **manuel** : lister le fichier, ne pas résoudre automatiquement (intervention humaine requise)

```powershell
foreach ($f in $conflicts) {
    $strategie = <stratégie correspondante au pattern de $f>
    switch ($strategie) {
        "ours" { git checkout --ours $f; git add $f; Write-Output "Résolu (ours): $f" }
        "theirs" { git checkout --theirs $f; git add $f; Write-Output "Résolu (theirs): $f" }
        "manuel" { Write-Output "Résolution manuelle requise: $f" }
    }
}
```

### ÉTAPE-7 — Vérifier qu'aucun conflit automatique ne reste

```powershell
$remaining = git diff --name-only --diff-filter=U
if ($remaining) {
    Write-Output "Conflits restants (manuel): $remaining"
}
```

### ÉTAPE-8 — Committer la résolution

```powershell
git commit -m "chore: résoudre les conflits de merge origin/main sur <branch_name>"
```

### ÉTAPE-9 — Pousser la branche feature résolue

```powershell
git push origin <branch_name>
```

### ÉTAPE-10 — Enregistrer preuve DAX (merge, résolution de conflits)

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branch_name> --action merge --auto --skill git-pr-conflict-resolver --citizen git-push-sentinel --status ok --details '{"conflicts_resolved":<N>,"files_resolved":["<f1>","<f2>"],"manual_files":["<m1>"]}'
```

## Usage

```powershell
# Via le skill router
skill-router.ps1 --skill git-pr-conflict-resolver --repo SKILLS --branch feat/xxx --target-branch main
```

## Anti-patterns

- Ignorer les conflits et tenter un push direct sur main.
- Utiliser `git rebase` au lieu de `git merge` pour résoudre les conflits (rebase forcé interdit).
- Résoudre tous les conflits d'un coup sans les lister un par un.
- Oublier l'enregistrement de preuve DAX après résolution.

## References

- **Design** : `designs/git-branch-lifecycle/`
- **Design** : `designs/git-upstream-remediation/`
- **Citizen** : `citizens/git-push-sentinel/validate.py`
