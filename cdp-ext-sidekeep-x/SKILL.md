---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_SIDEKEEP_X_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-sidekeep-x/SKILL.md
---

# Skill - cdp-ext-sidekeep-x

## Objectif

Reference et documente l'extension Chromium **Sidekeep-X** (manifest v3). Barre latérale souveraine pour Keep et outils futurs (ENV2). Cible `https://keep.google.com/*` avec sidePanel et declarativeNetRequest.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\sidekeep-x\`
- Cible hôte : `https://keep.google.com/*`
- Side panel : `panel/index.html`

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | Sidekeep-X |
| Version | 1.0.2 |
| Manifest version | 3 |
| Default locale | en |
| Permissions | declarativeNetRequestWithHostAccess, sidePanel, storage |
| Host permissions | https://keep.google.com/* |
| Side panel | panel/index.html |
| Background | background/background.js (service worker) |
| Declarative net request | ruleset_1 (net_request.json) |

## Declencheur

Toute mention de : 'sidekeep-x', 'extension sidekeep', 'barre laterale keep', 'google keep sidebar', 'declarative net request'.

## Contraintes

- **Attach-only** : cible CDP sur `https://keep.google.com/*` (port 9222, Profil 2 authentifié).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Surface privée** : Keep nécessite authentification Google.
- **Barre latérale** : sidePanel pour affichage persistant des notes Keep.
- **Filtre réseau** : declarativeNetRequestWithHostAccess pour modification/observation des requêtes Keep.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet Keep
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- État du side panel Sidekeep-X et des règles de filtrage réseau.

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\sidekeep-x\`
- Background : `background/background.js`
- Net request rules : `net_request.json`
- Règle territoire : `chromium-profile2-territory-respect.md`

## IntentHash

`0xSKILL_CDP_EXT_SIDEKEEP_X_20261124`

## Version

1.0.0
