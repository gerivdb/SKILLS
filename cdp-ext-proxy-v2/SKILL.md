---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_PROXY_V2_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-proxy-v2/SKILL.md
---

# Skill - cdp-ext-proxy-v2

## Objectif

Reference et documente l'extension Chromium **Proxy Synaptic DOM Bridge - Gemini v2** (manifest v3). Pont synaptique DOM entre Gemini et l'essaim ENV2/ENV3 avec WebSocket vers le serveur local (port 8796) et traçabilité WAL 0x244.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chromium-proxy-v2\`
- Cible hôte : `https://gemini.google.com/app/*` + `http://127.0.0.1:8796/*`
- Serveur local : `ws://localhost:8796`

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | Proxy Synaptic DOM Bridge - Gemini v2 |
| Version | 1.0.0 |
| Manifest version | 3 |
| Permissions | activeTab, scripting, storage |
| Host permissions | https://gemini.google.com/*, http://127.0.0.1:8796/* |
| Content script | content.js sur gemini.google.com/app/* |
| Background | background.js (service worker, type module) |
| Web accessible resources | injector.js |

## Declencheur

Toute mention de : 'proxy v2', 'dom-bridge v2', 'websocket 8796', 'wal 0x244', 'injection gemini v2'.

## Contraintes

- **Attach-only** : cible CDP sur `https://gemini.google.com/app/*` (port 9222).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Profil 2 obligatoire** : Chromium Profil 2 authentifié.
- **WebSocket local** : le content script initie une connexion WS vers `ws://localhost:8796` pour l'essaim ENV2.
- **Injection** : via `window.postMessage` (source `dom-bridge-external`, type `INJECT_PROMPT`) ou via WebSocket entrant.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet Gemini
- `WS_LOCAL` : `ws://localhost:8796` (serveur ENV2)
- `PROMPT` : texte à injecter
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- État du pont : isGenerating, lastResponseText, cycleId, websocket state.
- Traçabilité WAL 0x244 avec merkleLeaf.

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chromium-proxy-v2\`
- Content script : `content.js`
- DomService : `dom-service.js`
- Règle territoire : `chromium-profile2-territory-respect.md`

## IntentHash

`0xSKILL_CDP_EXT_PROXY_V2_20261124`

## Version

1.0.0
