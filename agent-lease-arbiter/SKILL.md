---
name: agent-lease-arbiter
description: Élimine les blocages fantômes (stale leases) dans le fichier leases.jsonl en détectant les sessions mortes et en cassant les verrous obsolètes. Utilise ce skill quand un agent refuse de modifier un fichier car un agent mort détient encore le verrou.
version: 1.0.0
intent_hash: 0xAGENT_LEASE_ARBITER_20261025
---

# Agent Lease Arbiter

## Objectif
Éliminer les blocages fantômes où un agent refuse de modifier un fichier car une session morte ou gelée détient encore le verrou dans `leases.jsonl`. L'arbitre corrèle le `sessionId` du détenteur du bail avec les processus en cours et casse le verrou si la session est inactive depuis plus de `T_MAX` (30 minutes par défaut).

## Déclencheur
- Conflit de verrou sur un fichier
- Refus de commit par `pre-commit-sibling-guard.ps1`
- Fichier verrouillé depuis plus de 30 minutes
- Clôture de session (SESSION-CLOSEOUT)

## Prérequis
- Fichier `.kilo/leases.jsonl` présent dans le repo
- Fichier `.kilo/.mainline_queue.jsonl` (optionnel, pour la file d'attente)
- Accès en lecture aux processus système (`Get-Process`)

## Protocole

### Étape 1 - Parser les fichiers de baux
```powershell
Get-Content -LiteralPath ".kilo\leases.jsonl" | ConvertFrom-Json
Get-Content -LiteralPath ".kilo\.mainline_queue.jsonl" | ConvertFrom-Json
```

### Étape 2 - Corréler sessionId avec les processus en cours
Pour chaque bail actif :
1. Extraire le `sessionId` du détenteur
2. Vérifier si le processus associé à cette session existe (`Get-Process`)
3. Calculer l'âge du bail (`timestamp` vs `Get-Date`)

### Étape 3 - Décider du sort du bail

| Cas | Action |
|-----|--------|
| Session vivante et active (< T_MAX) | Conserver le bail |
| Session morte ou absente | Force-break-lease |
| Session inactive > T_MAX | Force-break-lease + alerte WAL |
| Bail orphelin sans sessionId | Force-break-lease + journalisation |

### Étape 4 - Casser le verrou (force-break-lease)
1. Supprimer l'entrée du bail dans `leases.jsonl`
2. Enregistrer l'arbitrage dans le WAL (Write-Ahead Log)
3. Notifier les sessions en attente via la file `.mainline_queue.jsonl`

## Sortie standard

```yaml
leases_total: <N>
leases_active: <A>
leases_stale: <S>
leases_broken: <B>
wal_entries: <W>
errors: []
```

## Anti-patterns bloquants
- Casser un bail détenu par une session vivante et active
- Modifier `leases.jsonl` sans verrouillage atomique (risque de corruption)
- Oublier d'enregistrer l'arbitrage dans le WAL
- Ne pas corriger `.mainline_queue.jsonl` après un force-break-lease

## Référence ADR
- **ADR** : ADR-2026-06-28-001-LOGICAL-ARCHITECTURE-N1-N4
- **IntentHash** : 0xAGENT_LEASE_ARBITER_20261025
- **Dépôt** : gerivdb/GeriCode
- **Statut ADR** : proposed

## Script cible
`scripts/arbitrate_leases.py`