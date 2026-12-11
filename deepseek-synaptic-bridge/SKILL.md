---
type: SKILL
version: "1.0.0"
status: active
intent_hash: 0xSKILL_DEEPSEEK_SYNAPTIC_BRIDGE_20261128
shard_id: "G"
turn_counter: "1"
timestamp: "2026-11-28T06:00:00Z"
wal_reference: "0x243"
stratum: "L4-TOOLS"
invariants:
  friction: 0.0
  entropy: 0.0
---

# Skill : deepseek-synaptic-bridge — Pont M3SynapticBridge pour DEEP-X (DeepSeek)

## Déclencheur
Toute requête nécessitant l'injection de prompt, l'extraction de réponse, ou la traçabilité WAL 0x243 sur l'extension DEEP-X ciblant `https://chat.deepseek.com/*` via le contrat `window.SynapticBridge` v1.0.0-M3.

## Protocole

### Étape 1 — Vérifier que DEEP-X est chargé
Vérifier dans `chrome://extensions/` que DEEP-X v0.4.5 est actif. Le content script `content.js` doit avoir été injecté dans l'onglet `https://chat.deepseek.com/*`.

### Étape 2 — Vérifier window.SynapticBridge
Dans la console DevTools de l'onglet DeepSeek (CDP port 9222, Profil 2), exécuter :
```javascript
console.log(window.SynapticBridge)
```
Résultat attendu : objet avec `version: "1.0.0-M3"`, `provider: "deepseek"`, `sendPrompt`, `getLastResponse`, `onResponseComplete`, `exportSessionWAL`.

### Étape 3 — Injecter un prompt (postMessage)
```javascript
window.postMessage({
  source: 'deepseek-bridge-external',
  type: 'INJECT_PROMPT',
  payload: { prompt: '<texte du prompt>' }
}, '*');
```

### Étape 4 — Récupérer la dernière réponse
```javascript
const result = await window.SynapticBridge.getLastResponse();
// { text: "...", hash: "<sha-256>", isComplete: true, messageCount: N }
```

### Étape 5 — Archivation WAL 0x243
Chaque réponse extraite via `getLastResponse()` ou `exportSessionWAL()` est automatiquement archivée dans `chrome.storage.local` sous la clé `wal_0x243_entries` avec hash SHA-256 et timestamp UTC ISO-8601.

## Dépendances
- `m3-synaptic-wal-archiver` (archivation WAL 0x243)
- `chromium-profile-2` (pilotage CDP Chromium Profil 2)

## Référence ADR
- **ADR** : Charte du Pôle Web (`D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\docs\CHARTE-POLE-WEB-EXTENSIONS.md`)
- **IntentHash** : `0xSKILL_DEEPSEEK_SYNAPTIC_BRIDGE_20261128`
- **Dépôt** : gerivdb/DEEP-X (L4-TOOLS)
- **Fichier source** : `D:\DO\WEB\TOOLS\L4-TOOLS\DEEP-X\chrome\content.js`
