---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CLAWX_DOM_BRIDGE_20261201
status: active
name: clawer-x-dom-bridge
description: "Pont CLAW-X ↔ Proxy Synaptique DOM Bridge via CDP (Runtime.evaluate). Claws : inject_prompt, extract_response, get_dom_bridge_state, write_idb_shared, read_idb_shared. IndexedDB partagé clawx_dom_sync."
location: "D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo-clawx-dombridge\.kilo\scripts\clawx_dombridge_bridge.py"
corridor_target: "bae6bd6aab4e9ecf#clawx-dombridge-kilo1"
corridor_logic: "bae6bd6aab4e9ecf"
instance_version: "Kilo_v1.0.1.1"
worktree: "feat/clawx-dombridge-integration"
targets: ["gemini", "deepseek", "qwen"]
claws: ["inject_prompt", "extract_response", "get_dom_bridge_state", "write_idb_shared", "read_idb_shared"]
idb_schema: "clawx_dom_sync"
idb_stores: ["messages", "claws", "sync_log"]
untracked: false
---

# SKILL — CLAW-X ↔ Proxy Synaptique DOM Bridge

## Objectif

Pont CLAW-X ↔ Proxy Synaptique DOM Bridge (extension `chrome-ext-clawx` ↔ `chrome-ext-chromium-dom-bridge`) via CDP (Runtime.evaluate sur le content script injecté). IndexedDB partagé `clawx_dom_sync` pour synchronisation inter-extensions.

## Claws disponibles

| Claw | Fonction |
|------|----------|
| `inject_prompt` | Envoie un prompt au DOM Bridge pour injection dans Gemini via `window.DOMBridgeAPI.injectPrompt` |
| `extract_response` | Extrait la dernière réponse assistant via `window.DOMBridgeAPI.extractResponseText` |
| `get_dom_bridge_state` | Récupère l'état actuel du DOM Bridge via `window.DOMBridgeAPI.getState` |
| `write_idb_shared` | Écrit un enregistrement dans l'IndexedDB partagé `clawx_dom_sync` |
| `read_idb_shared` | Lit le statut de l'IDB partagé |

## IndexedDB partagé (clawx_dom_sync)

| Magasin | Clé primaire | Index |
|---------|-------------|-------|
| `messages` | `id` (auto-incrémenté) | `shard_id`, `ts`, `conversation_id`, `interface`, `source_extension`, `target_extension` |
| `claws` | `id` (auto-incrémenté) | `claw_name`, `status`, `ts` |
| `sync_log` | `id` (auto-incrémenté) | `ts`, `direction` |

## Communication

- `chrome.runtime.sendMessage` depuis le content script CLAW-X vers le content script DOM Bridge
- Relayé par CDP `Runtime.evaluate` sur le port 9222 (Profil 2)
- `window.DOMBridgeAPI` exposé par le content script DOM Bridge

## IntentHash

**0xSKILL_CLAWX_DOM_BRIDGE_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS
