---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_ENV6_BRIDGE_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-env6-bridge/SKILL.md
---

# Skill - cdp-ext-env6-bridge

## Objectif

Reference et documente l'extension Chromium **ENV6 Bridge** (manifest v3). Multi-shard inject + unified memory pour les conversations ENV6, ciblant `https://chat.deepseek.com/*` avec sidePanel.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-env6-bridge\`
- Cible hôte : `https://chat.deepseek.com/*` (notamment `/a/chat/s/*`)
- Side panel : `sidepanel/sidepanel.html`

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | ENV6 Bridge |
| Version | 0.1.0 |
| Manifest version | 3 |
| Permissions | sidePanel, storage, tabs, scripting |
| Host permissions | https://chat.deepseek.com/* |
| Content script | content_deepseek.js sur chat.deepseek.com/a/chat/s/* |
| Background | background.js (service worker) |
| Action | default_title "ENV6 Bridge" |

## Declencheur

Toute mention de : 'env6 bridge', 'extension env6', 'deepseek bridge', 'multi-shard inject', 'unified memory env6'.

## Contraintes

- **Attach-only** : cible CDP sur `https://chat.deepseek.com/*` (port 9222, Profil 2 authentifié).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Surface privée** : chat.deepseek.com nécessite authentification (Google/GitHub).
- **Multi-shard** : injection et mémoire unifiée across shards ENV6.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet DeepSeek
- `PROMPT` : texte à injecter
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- État du side panel et des content scripts injectés.

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-env6-bridge\`
- Content script : `content_deepseek.js`
- Skill lié : `cdp-deepseek-navigation`

## IntentHash

`0xSKILL_CDP_EXT_ENV6_BRIDGE_20261124`

## Version

1.0.0
