---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_QWX_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-qwx/SKILL.md
---

# Skill - cdp-ext-qwx

## Objectif

Reference et documente l'extension Chromium **QWX** (manifest v3). M3 Sovereign Extension pour qwen — Local-First, zero external calls. Cible `http://127.0.0.1:8810/*` avec background service worker et content script. Version déployée 1.0.1, version source 2.0.0.

## URL / cible

- Extension source : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\QWX\`
- Extension déployée : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\deploy\extensions\QWX\`
- Cible hôte : `http://127.0.0.1:8810/*`
- Action : popup avec icône, background service worker (type module)

## Manifest (résumé, version source 2.0.0)

| Champ | Valeur |
|-------|--------|
| Nom | QWX |
| Version | 2.0.0 (source) / 1.0.1 (déployé) |
| Manifest version | 3 |
| Permissions | activeTab, storage, scripting, tabs |
| Host permissions | http://127.0.0.1:8810/* |
| Content script | content.js + content.css sur localhost:8810/* |
| Background | background.js (service worker, type module) |
| Web accessible resources | background.js, content.js, utils.js |

## Declencheur

Toute mention de : 'qwx', 'extension qwx', 'm3 sovereign qwen', 'port 8810', 'qwen bridge'.

## Contraintes

- **Attach-only** : cible CDP sur une page localhost (port 9222).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Service local** : interagit avec `http://127.0.0.1:8810/*` (M3 backend local pour Qwen).
- **Local-First, zero external calls** : pas d'appel vers l'extérieur.
- **Profil 2 obligatoire** : Chromium Profil 2.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet cible
- `API_URL` : `http://127.0.0.1:8810/*`
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- État de l'extension QWX et du backend M3 local Qwen.

## Références

- Extension source : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\QWX\`
- Extension déployée : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\deploy\extensions\QWX\`
- Content script : `content.js`
- Background : `background.js`
- Skill lié : `cdp-qwen-navigation`

## IntentHash

`0xSKILL_CDP_EXT_QWX_20261124`

## Version

1.0.0
