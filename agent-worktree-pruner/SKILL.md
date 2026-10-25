---
name: agent-worktree-pruner
description: Empêche l'asphyxie du workspace en archivant et nettoyant automatiquement les worktrees Git orphelins ou mergés. Utilise ce skill quand le nombre de worktrees actifs dépasse le seuil ou qu'il faut réconcilier agent-manager.json.
version: 1.0.0
intent_hash: 0xAGENT_WORKTREE_PRUNER_20261025
---

# Agent Worktree Pruner

## Objectif
Maintenir l'hygiène du workspace Git en supprimant les worktrees orphelins, les worktrees associés à des branches déjà mergées dans `main`, et en réconciliant immédiatement `.kilo/agent-manager.json` pour éviter toute désynchronisation.

## Déclencheur
- Plus de 10 worktrees actifs enregistrés dans `.kilo/agent-manager.json`
- Présence de branches mergées dans `main`
- Clôture de session (SESSION-CLOSEOUT)
- Avant toute création de nouveau worktree

## Prérequis
- Repo git valide avec `.kilo/agent-manager.json`
- Accès en écriture au repo
- Remote `origin` configuré

## Protocole

### Étape 1 - Lister les worktrees actifs
```powershell
git worktree list
```

### Étape 2 - Comparer avec les branches mergées dans main
```powershell
$defaultBranch = git symbolic-ref refs/remotes/origin/HEAD | ForEach-Object { $_.Split('/') | Select-Object -Last 1 }
$merged = git branch --merged origin/$defaultBranch | ForEach-Object { $_.Trim() -replace '^\*', '' -replace '\s+', '' }
```

### Étape 3 - Détecter les worktrees orphelins (> 48h sans commit)
Pour chaque worktree :
1. Vérifier `git -C <worktree_path> log -1 --format=%ct`
2. Si l'âge > 48h et que la branche est mergée -> candidat à suppression
3. Sauvegarder les diffs non committés avant suppression si nécessaire

### Étape 4 - Suppression sécurisée
```powershell
git worktree remove <worktree_path> --force
git branch -d <branch_name>
```

### Étape 5 - Réconcilier agent-manager.json
Supprimer les entrées `worktrees` orphelines et les sessions rattachées aux worktrees supprimés.

## Sortie standard

```yaml
worktrees_total: <N>
worktrees_pruned: <M>
worktrees_kept: <K>
branches_deleted: <D>
agent_manager_reconciled: true
errors: []
```

## Anti-patterns bloquants
- Supprimer un worktree sans vérifier si des diffs non committés existent
- Supprimer `main` ou le worktree courant
- Utiliser `--force` sans vérification préalable de l'état git
- Oublier de réconcilier agent-manager.json après suppression

## Référence ADR
- **ADR** : ADR-2026-06-28-001-LOGICAL-ARCHITECTURE-N1-N4
- **IntentHash** : 0xAGENT_WORKTREE_PRUNER_20261025
- **Dépôt** : gerivdb/GeriCode
- **Statut ADR** : proposed

## Script cible
`scripts/prune_worktrees.ps1`