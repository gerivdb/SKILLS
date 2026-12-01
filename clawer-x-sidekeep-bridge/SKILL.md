---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CLAWX_SIDEKEEP_BRIDGE_20261201
status: active
name: clawer-x-sidekeep-bridge
description: "Pont CLAW-X ↔ Sidekeep-X (Keep) via postMessage. Claws : discover_sidekeep, inject_via_synaptic, extract_via_synaptic, sync_wal_0x243, health_check_core. Corridor #clawx-keep-kilo1."
location: "D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\sidekeep-x\scripts\clawer_bridge.js"
corridor_target: "bae6bd6aab4e9ecf#clawx-keep-kilo1"
corridor_logic: "bae6bd6aab4e9ecf"
instance_version: "Kilo_v1.0.1.1"
worktree: "feat/clawx-dombridge-integration"
targets: ["keep"]
claws: ["discover_sidekeep", "inject_via_synaptic", "extract_via_synaptic", "sync_wal_0x243", "health_check_core"]
untracked: false
---

# SKILL — Pont CLAW-X ↔ Sidekeep-X (Keep)

## Objectif

Pont bidirectionnel entre CLAW-X (content_keep.js / daemon CDP) et Sidekeep-X (SynapticBridge) sur Google Keep. Utilise `window.postMessage` pour communiquer avec `window.ClawerBridgeAPI` (exposé par `clawer_bridge.js`) qui relaie vers `window.SynapticBridge` de Sidekeep-X.

## Architecture de communication

```
CLAW-X Daemon CDP (clawer-x-daemon-cdp)
       ↓ CDP Runtime.evaluate
CLAW-X content_keep.js (inject_keep, extract_keep)
       ↓ window.postMessage {source: 'clawer-x-bridge'}
Sidekeep-X clawer_bridge.js (window.ClawerBridgeAPI)
       ↓ Appel direct JS
Sidekeep-X content.js (window.SynapticBridge)
       ↓ UI Keep
```

## Claws disponibles

| Claw | Fonction | Implémentation |
|------|----------|----------------|
| `discover_sidekeep` | Vérifie la présence et version de Sidekeep-X | `window.ClawerBridgeAPI.getState()` |
| `inject_via_synaptic` | Injecte un prompt via SynapticBridge | `window.ClawerBridgeAPI.injectPrompt(prompt)` |
| `extract_via_synaptic` | Extrait la dernière note via SynapticBridge | `window.ClawerBridgeAPI.extractResponse()` |
| `sync_wal_0x243` | Synchronise le WAL 0x243 vers KEEP-X Core | `window.ClawerBridgeAPI.syncWAL()` → POST /wal |
| `health_check_core` | Vérifie la disponibilité de KEEP-X Core | `window.ClawerBridgeAPI.healthCheckCore()` → GET /health |

## Protocole postMessage

### Requête (depuis CLAW-X)
```javascript
window.postMessage({
  source: 'clawer-x-bridge',
  type: 'INJECT_PROMPT' | 'EXTRACT_RESPONSE' | 'GET_STATE' | 'SYNC_WAL' | 'HEALTH_CHECK_CORE',
  payload: { prompt: '...' },  // optionnel selon type
  requestId: 'uuid-v4'         // pour corréler la réponse
}, '*');
```

### Réponse (depuis Sidekeep-X clawer_bridge.js)
```javascript
window.postMessage({
  source: 'clawer-x-bridge',
  type: 'RESPONSE',
  requestId: 'uuid-v4',
  payload: { ok: true, ... } | { ok: false, error: '...', message: '...' }
}, '*');
```

## Flux d'injection (Gemini → Keep)

1. **Utilisateur (Gemini)** : "Crée une note Keep : 'Acheter du lait'"
2. **CLAW-X Daemon CDP** : corridor `#clawx-keep-kilo1` → `inject_keep` (ou `inject_via_synaptic`)
3. **content_keep.js** : `window.postMessage({source: 'clawer-x-bridge', type: 'INJECT_PROMPT', payload: {prompt}})`
4. **clawer_bridge.js** : `ClawerBridgeAPI.injectPrompt()` → `SynapticBridge.sendPrompt()` → UI Keep
5. **Note créée** sur keep.google.com
6. **WAL 0x243 auto** : `SynapticBridge.walWrite()` → `chrome.storage.local['wal_0x243_entries']`
7. **Sync WAL** : `sync_wal_0x243()` → `exportSessionWAL()` → POST /wal → KEEP-X Core (SQLite)

## Flux d'extraction (Keep → Gemini)

1. **Utilisateur (Gemini)** : "Lis mes dernières notes Keep"
2. **CLAW-X Daemon CDP** : corridor `#clawx-keep-kilo1` → `extract_via_synaptic`
3. **clawer_bridge.js** : `ClawerBridgeAPI.extractResponse()` → `SynapticBridge.getLastResponse()`
4. **Résultat** : `{text, hash, isComplete, messageCount}` format standardisé
5. **Réponse Gemini** : "Voici vos 3 dernières notes : [...]"

## Corridor d'isolation

- **Corridor** : `#clawx-keep-kilo1` (partagé avec content_keep.js)
- **Logique partagée** : `bae6bd6aab4e9ecf`
- **Garde-fou** : `verify_tab_url_fragment()` vérifie le fragment avant connexion CDP

## Dépendances

- Extension **Sidekeep-X** v1.0.2.2+ (manifest.json avec `clawer_bridge.js` + `externally_connectable`)
- Extension **CLAW-X** v1.0.1.2+ (content_keep.js + host_permission keep.google.com)
- **KEEP-X Core** daemon actif sur `http://127.0.0.1:8822` (POST /wal, GET /health)
- Corridor `#clawx-keep-kilo1` déclaré dans `cdp_gateway_kilo.py`

## IntentHash

**0xSKILL_CLAWX_SIDEKEEP_BRIDGE_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS
- **ADR requis** : ADR-XXX-KEEP-CLAWX-HARMONIZATION, ADR-XXX-WAL-0x243-SYNC