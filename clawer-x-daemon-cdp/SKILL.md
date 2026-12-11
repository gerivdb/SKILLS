---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CLAWX_DAEMON_CDP_20261201
status: active
name: clawer-x-daemon-cdp
description: "Daemon CDP ENV2<->agents LLM. Protocole d'Exécution Atomique, gatekeeper, WAL 0x243, garde-fou fragment d'URL corridor, unkernel-x orchestrateur intégré."
location: "D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo-clawx-dombridge\.kilo\scripts\cdp_gateway_kilo.py"
corridor_target: "bae6bd6aab4e9ecf#clawx-dombridge-kilo1"
corridor_logic: "bae6bd6aab4e9ecf"
instance_version: "Kilo_v1.0.1.1"
worktree: "feat/clawx-dombridge-integration"
targets: ["gemini", "deepseek", "qwen"]
claws: ["inject", "extract", "info", "store", "query", "screenshot", "export_wal", "query_memory", "inject_prompt", "extract_response", "get_dom_bridge_state", "write_idb_shared", "read_idb_shared", "run_unkernel", "get_task_status", "list_tasks", "cancel_task", "clawx_unkernel_status", "build_unkernel"]
untracked: false
---

# SKILL — CLAW-X Daemon CDP

## Objectif

Daemon CDP ENV2↔agents LLM (Gemini, Qwen, DeepSeek) pilotant l'extension CLAW-X MV3 via port 9222 (Profil 2). Implémente le Protocole d'Exécution Atomique, le gatekeeper, la traçabilité WAL 0x243, le garde-fou de fragment d'URL (isolement des couloirs), et l'orchestrateur unkernel-x (Axe 9).

## Protocole d'Exécution Atomique (Bon de Travail Atomique)

Quand `execution_flag: true` dans le payload :

1. **Valide via le gatekeeper** (action_type: "build")
2. **Écrit les fichiers cibles** (si spécifiés dans le contenu)
3. **Commit git** avec le hash de la conversation comme message
4. **Si `execution_target == "unkernel"`** : exécute la commande dans le noyau wasm unkernel-x

## Claws disponibles

| Claw | Fonction |
|------|----------|
| `inject` | Écrire dans le composeur de conversation |
| `extract` | Lire les messages assistant du DOM |
| `info` | Informations sur la page/interface |
| `store` / `query` | Mémoire IndexedDB CLAW-X |
| `screenshot` | Capture d'écran via CDP `Page.captureScreenshot` |
| `export_wal` | Export WAL 0x243 vers fichier JSON |
| `query_memory` | Requête IndexedDB CLAW-X |
| `inject_prompt` | Via DOM Bridge `window.DOMBridgeAPI.injectPrompt` |
| `extract_response` | Via DOM Bridge `window.DOMBridgeAPI.extractResponseText` |
| `get_dom_bridge_state` | État du DOM Bridge |
| `write_idb_shared` | Écriture IndexedDB partagé `clawx_dom_sync` |
| `read_idb_shared` | Lecture IndexedDB partagé |
| `run_unkernel` | Exécute du code dans le noyau wasm unkernel-x |
| `get_task_status` | Statut d'une tâche unkernel |
| `list_tasks` | Liste toutes les tâches unkernel |
| `cancel_task` | Annule une tâche unkernel |
| `clawx_unkernel_status` | Statut complet de l'orchestrateur unkernel |
| `build_unkernel` | Build le SDK unkernel (pnpm build) |

## Garde-fous

- **Isolation des couloirs** : `verify_tab_url_fragment()` vérifie que l'URL de l'onglet cible contient `#clawx-dombridge-kilo1` avant toute connexion CDP. STOP si non conforme.
- **BDCP** : Aucun appel réseau sortant direct. Port 9222 local uniquement.
- **Atomic commit** : Max 3 fichiers par commit, max 30 min entre commits.
- **Preuve fraîche** : Hash SHA-256 + horodatage UTC pour chaque exécution.

## IntentHash

**0xSKILL_CLAWX_DAEMON_CDP_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS (versionning 4 décimales)
