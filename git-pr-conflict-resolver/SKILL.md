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
outputs:
  - type: conflicts_resolved
    description: "Nombre de conflits résolus"
  - type: files_resolved
    description: "Liste des fichiers résolus"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=merge, résolution de conflits)"
tools:
  - powershell
  - git
governance:
  adr: ADR-GIT-UPSTREAM-REMEDIATION
  design: git-branch-lifecycle
  design: git-upstream-remediation
  citizen: git-push-sentinel
---
# Skill : Git PR Conflict Resolver

## Description

Assister à la résolution de conflits un par un sur une branche feature (avant push). Le processus merge `origin/main` dans la feature, liste les fichiers en conflit, et pour chaque fichier applique une stratégie (ours, theirs, ou résolution manuelle), puis commet le résultat.

## When to use

- Quand `git merge origin/main` sur une branche feature produit des conflits.
- Avant d'ouvrir une PR, pour s'assurer que la feature est intégrable sur `main`.
- Pour résoudre les conflits un par un, de manière traçable.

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

### ÉTAPE-5 — Résoudre chaque conflit un par un

Pour chaque fichier en conflit, choisir une stratégie :

- **ours** : garder la version de la feature (`git checkout --ours <fichier>`)
- **theirs** : garder la version de main (`git checkout --theirs <fichier>`)
- **manuel** : éditer le fichier, résoudre les marqueurs de conflit, puis `git add <fichier>`

```powershell
foreach ($f in $conflicts) {
    # Exemple : stratégie ours
    git checkout --ours $f
    git add $f
    Write-Output "Résolu (ours): $f"
}
```

### ÉTAPE-6 — Committer la résolution

```powershell
git commit -m "chore: résoudre les conflits de merge origin/main sur <branch_name>"
```

### ÉTAPE-7 — Pousser la branche feature résolue

```powershell
git push origin <branch_name>
```

### ÉTAPE-8 — Enregistrer preuve DAX (merge, résolution de conflits)

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
$hash = <SHA-256 du commit de résolution>
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch <branch_name> --action merge --sha256 $hash --timestamp-utc $ts --skill git-pr-conflict-resolver --citizen git-push-sentinel --status ok --details '{"conflicts_resolved":<N>,"files_resolved":["<f1>","<f2>"]}'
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
