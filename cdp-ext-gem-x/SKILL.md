---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_GEM_X_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-gem-x/SKILL.md
---

# Skill - cdp-ext-gem-x

## Objectif

Reference et documente l'extension Chromium **GEM-X** (manifest v3). M3 Sovereign Extension pour gemini — Local-First, basé sur DEEP-X ADN. Cible `https://gemini.google.com/*` et `http://127.0.0.1:8810/*` avec background service worker et content script.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\deploy\extensions\GEM-X\`
- Cible hôte : `https://gemini.google.com/*` + `http://127.0.0.1:8810/*`
- Action : popup avec icône, background service worker (type module)

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | GEM-X |
| Version | 2.0.0 |
| Manifest version | 3 |
| Permissions | activeTab, storage, scripting, tabs |
| Host permissions | http://127.0.0.1:8810/* |
| Content script | content.js + content.css sur gemini.google.com/* et localhost:8810/* |
| Background | background.js (service worker, type module) |
| Web accessible resources | background.js, content.js, popup.js, popup.html, popup-theme.js, utils.js |

## Declencheur

Toute mention de : 'gem-x', 'extension gem-x', 'm3 sovereign gemini', 'port 8810', 'deep-x adn'.

## Contraintes

- **Attach-only** : cible CDP sur `https://gemini.google.com/*` (port 9222, Profil 2 authentifié).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Service local** : interagit avec `http://127.0.0.1:8810/*` (M3 backend local).
- **Local-First** : pas d'appel externe, tout est hébergé ou inline.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet Gemini
- `API_URL` : `http://127.0.0.1:8810/*`
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- État de l'extension GEM-X et du backend M3 local.

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\deploy\extensions\GEM-X\`
- Content script : `content.js`
- Background : `background.js`
- Règle territoire : `chromium-profile2-territory-respect.md`
- Design système : `unified-design/designs/deploiement-coordonne-m3-tree-branch/design.yaml`

## IntentHash

`0xSKILL_CDP_EXT_GEM_X_20261124`

## Version

1.0.0
