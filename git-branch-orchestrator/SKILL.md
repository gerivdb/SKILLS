---
name: git-branch-orchestrator
description: >
  Orchestre tout le flux PR pour N branches (checkout → merge origin/main → push
  → ouvrir PR → review → merge → preuve DAX). Traite une liste de branches
  séquentiellement ou en parallèle selon dépendances.
version: "1.0.0"
status: active
layer: L4
intent_hash: 0xSKILL_GIT_BRANCH_ORCHESTRATOR_20261212
triggers:
  - "orchestre flux PR"
  - "git branch orchestrator"
  - "orchestrateur branches PR"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: branch_list
    description: "Liste des branches feature à traiter (une par ligne)"
  - type: target_branch
    description: "Branche cible (défaut: main)"
  - type: parallel
    description: "Traitement parallèle des branches indépendantes (vrai/faux, défaut faux)"
  - type: token_source
    description: "Source du token GitHub (keyring)"
outputs:
  - type: processed_branches
    description: "Liste des branches traitées avec statut (mergée, sautée, bloquée)"
  - type: pr_numbers
    description: "Numéros de PR ouverts et mergés"
  - type: proof_dax
    description: "Enregistrements DAX git_proofs pour chaque action (pr-create, pr-review, pr-merge)"
tools:
  - python
  - git
  - requests
governance:
  adr: ADR-GOVERNANCE-GATE
  design: git-push-orchestrator
  primitive: git-branch-merge-primitive
  primitive: git-pr-api-primitive
  primitive: git-dax-proof-primitive
  citizen: git-push-sentinel
  citizen: git-repo-guardian
---
# Skill : Git Branch Orchestrator

## Description

Orchestre le flux PR complet pour N branches d'un dépôt git. Pour chaque branche :
checkout → fetch → merge origin/main → résolution conflits → push → ouverture PR via
API GitHub → review → merge → enregistrement preuve DAX.

## When to use

- Traiter une liste de branches feature en attente de merge sur `main`.
- Automatiser le cycle complet PR pour éviter les 25 checkouts/merges manuels.
- Garantir qu'aucun push direct sur `main` n'a lieu et qu'aucune preuve DAX n'est oubliée.

## Process

### ÉTAPE-1 — Vérifier dirty state (bloquant, sauf interception-log.txt)

```powershell
$status = git status --short | Where-Object { $_ -notlike '*interception-log.txt' }
if ($status) {
    Write-Output "BLOQUANT: Dépôt dirty détecté avant orchestration"
    exit 1
}
```

### ÉTAPE-2 — Pour chaque branche de la liste (séquentiel ou parallèle)

```
1. git checkout <branche>
2. git fetch origin
3. git merge origin/main  (résoudre via git-merge-conflict-resolver-auto / stratégie déclarée)
4. git push origin <branche>  (git-hook-compliance-manager si hook BRGS bloquant)
5. git-pr-reviewer : ouvrir PR via POST /repos/gerivdb/<repo>/pulls
6. Review PR : inspection des diffs, validation mergeable
7. git-pr-merger : PUT /repos/gerivdb/<repo>/pulls/<N>/merge
8. Enregistrer preuve DAX : action=pr-merge, skill=git-branch-orchestrator, citizen=git-push-sentinel
9. Passer à la branche suivante
```

### ÉTAPE-3 — Gestion des branches déjà dans main (ahead=0)

Si `git rev-list --count origin/main..<branche>` = 0 → sauter la branche (déjà mergée),
enregistrer preuve DAX action=pr-skip.

### ÉTAPE-4 — Rapport final

Écrire un rapport JSON récapitulant : branches traitées, PR ouvertes, PR mergées,
preuves DAX, erreurs éventuelles.

## Usage

```powershell
# Via le skill router
skill-router.ps1 --skill git-branch-orchestrator --repo SKILLS --branch-list "feat/a-001,feat/b-002" --target-branch main

# Exemple d'invocation directe
python git-branch-orchestrator.py --repo-path "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS" --branches "feat/a-001" --target main
```

## Anti-patterns

- Pousser directement sur `main` au lieu de passer par une PR.
- Traiter une branche sans avoir vérifié le dirty state.
- Oublier l'enregistrement de preuve DAX après chaque action PR.
- Utiliser `gh CLI` pour ouvrir ou merger une PR (interdit, mode BDCP).

## References

- **Primitive** : `L0-CANON\RULES\primitives\git-branch-merge-primitive.yaml`
- **Primitive** : `L0-CANON\RULES\primitives\git-pr-api-primitive.yaml`
- **Primitive** : `L0-CANON\RULES\primitives\git-dax-proof-primitive.yaml`
- **Design** : `designs/git-push-orchestrator/`
- **Citizen** : `citizens/git-push-sentinel/validate.py`
- **Citizen** : `citizens/git-repo-guardian/scan.py`
