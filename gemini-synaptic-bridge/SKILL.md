---
type: SKILL
version: "1.0.0"
status: active
intent_hash: 0xSKILL_GEMINI_SYNAPTIC_BRIDGE_20261128
shard_id: "G"
turn_counter: "1"
timestamp: "2026-11-28T06:00:00Z"
wal_reference: "0x243"
stratum: "L4-TOOLS"
invariants:
  friction: 0.0
  entropy: 0.0
---

# Skill : gemini-synaptic-bridge — Pont M3SynapticBridge pour GEM-X (Gemini)

## Déclencheur
Toute requête nécessitant l'injection de prompt, l'extraction de réponse, ou la traçabilité WAL 0x243 sur l'extension GEM-X ciblant `https://gemini.google.com/*` via le contrat `window.SynapticBridge` v1.0.0-M3.

## Protocole

### Étape 1 — Vérifier que GEM-X est chargé
Vérifier dans `chrome://extensions/` que GEM-X v2.0.0 est actif. Le content script `content.js` doit avoir été injecté dans l'onglet `https://gemini.google.com/*`.

### Étape 2 — Vérifier window.SynapticBridge
Dans la console DevTools de l'onglet Gemini (CDP port 9222, Profil 2), exécuter :
```javascript
console.log(window.SynapticBridge)
```
Résultat attendu : objet avec `version: "1.0.0-M3"`, `provider: "gemini"`, `sendPrompt`, `getLastResponse`, `onResponseComplete`, `exportSessionWAL`.

### Étape 3 — Injecter un prompt (postMessage)
```javascript
window.postMessage({
  source: 'gemini-bridge-external',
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
- **IntentHash** : `0xSKILL_GEMINI_SYNAPTIC_BRIDGE_20261128`
- **Dépôt** : gerivdb/GEM-X (L4-TOOLS)
- **Fichier source** : `D:\DO\WEB\TOOLS\L4-TOOLS\GEM-X\content.js`
