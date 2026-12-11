---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_UNKERNEL_X_ORCHESTRATOR_20261201
status: active
name: unkernel-x-orchestrator
description: "Orchestrateur léger unkernel.wasm pour CLAW-X v1.0.0 (ENV2). File de tâches asynchrones, traçabilité WAL 0x243, 0 réseau. Noyau Linux 7.x en WebAssembly (~70ms boot, ~48 MiB)."
location: "D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo-clawx-dombridge\.kilo\scripts\unkernel_runner.py"
corridor_target: "bae6bd6aab4e9ecf#clawx-dombridge-kilo1"
corridor_logic: "bae6bd6aab4e9ecf"
instance_version: "Kilo_v1.0.1.1"
worktree: "feat/clawx-dombridge-integration"
unkernel_repo: "D:\DO\WEB\TOOLS\L4-TOOLS\UNKERNEL-X"
unkernel_wasm: "js\unkernel.wasm"
node_bin: "node"
untracked: false
---

# SKILL — Orchestrateur léger unkernel-x (Axe 9)

## Objectif

Orchestrateur léger unkernel-x pour CLAW-X v1.0.0. Exécute du code shell/Node/Python dans un noyau Linux 7.x compilé en WebAssembly, sans dépendre d'une extension Chrome installée. Zero serveur, tout côté client.

## Fonctions disponibles

| Fonction | Fonction |
|----------|----------|
| `run_unkernel(command, timeout, task_id)` | Exécute une commande dans le noyau wasm unkernel-x |
| `unkernel_available()` | Vérifie si le runner est utilisable (wasm + node) |
| `build_unkernel()` | Tente de build le SDK unkernel (pnpm build) |
| `clawx_unkernel_status()` | Statut complet de l'orchestrateur |
| `get_task_status(task_id)` | Récupère le statut d'une tâche |
| `list_tasks()` | Liste toutes les tâches exécutées |
| `cancel_task(task_id)` | Annule une tâche (si pas encore terminée) |

## Traçabilité WAL 0x243

Chaque exécution est tracée dans `WAL/wal-0x243-cdp-gateway-kilo.jsonl` avec :
- Hash SHA-256 de l'évidence
- Horodatage UTC
- IntentHash : `0xUNKERNEL_X_FORK_20261130`
- Task ID unique (UUID)
- Commande exécutée
- Code retour et sortie

## État des tâches

| Statut | Description |
|--------|-------------|
| `success` | Exécution réussie |
| `failure` | Échec d'exécution |
| `timeout` | Dépassement du délai |
| `rejected` | Runner non disponible |
| `error` | Exception inattendue |
| `cancelled` | Annulé par l'utilisateur |

## IntentHash

**0xSKILL_UNKERNEL_X_ORCHESTRATOR_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS (versionning 4 décimales)
