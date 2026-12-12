---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_DEEPSEEK_EXPORTER_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-deepseek-exporter/SKILL.md
---

# Skill - cdp-ext-deepseek-exporter

## Objectif

Reference et documente l'extension Chromium **DeepSeek Exporter** (upstream, manifest v3). Export de conversations depuis DeepSeek AI. Cible `https://chat.deepseek.com/*` avec popup et content scripts (jszip, utils, content). Version 1.4.1.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L6-WORK\deepseek-exporter-upstream\chrome\`
- Cible hôte : `https://chat.deepseek.com/*`
- Popup : `popup.html`, Action avec icône

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | DeepSeek Exporter |
| Version | 1.4.1 |
| Manifest version | 3 |
| Permissions | activeTab, storage, scripting, tabs |
| Host permissions | https://chat.deepseek.com/* |
| Content scripts | jszip.min.js, utils.js, content.js + content.css sur chat.deepseek.com/* |
| Background | background.js (service worker) |
| Web accessible resources | Aucun |

## Declencheur

Toute mention de : 'deepseek exporter', 'extension deepseek exporter', 'export conversation deepseek', 'upstream deepseek'.

## Contraintes

- **Attach-only** : cible CDP sur `https://chat.deepseek.com/*` (port 9222, Profil 2 authentifié).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Surface privée** : DeepSeek nécessite authentification (Google/GitHub).
- **Export** : extraction des conversations DeepSeek (via jszip pour compression).
- **Upstream** : version originale, DEEP-X en est le fork souverain pour gerivdb.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet DeepSeek
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- Contenu extrait des conversations DeepSeek.

## Références

- Extension : `D:\DO\WEB\TOOLS\L6-WORK\deepseek-exporter-upstream\chrome\`
- Content script : `content.js`, `utils.js`
- Background : `background.js`
- Popup : `popup.html`
- Fork souverain : `cdp-ext-deep-x` (DEEP-X)
- Skill lié : `cdp-deepseek-navigation`

## IntentHash

`0xSKILL_CDP_EXT_DEEPSEEK_EXPORTER_20261124`

## Version

1.0.0
