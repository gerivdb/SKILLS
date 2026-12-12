---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_KEEP_X_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-keep-x/SKILL.md
---

# Skill - cdp-ext-keep-x

## Objectif

Reference et documente l'extension Chromium **KEEP-X Bridge** (manifest v3). Extraction de notes Keep + injection dans ENV6/DeepSeek. Scaffold MV3 ciblant `https://keep.google.com/*` et `https://chat.deepseek.com/*` avec sidePanel.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-keep-x\`
- Cible hôte : `https://keep.google.com/*` + `https://chat.deepseek.com/*`
- Side panel : `sidepanel/sidepanel.html`

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | KEEP-X Bridge |
| Version | 0.1.0 |
| Manifest version | 3 |
| Permissions | sidePanel, storage, tabs, scripting |
| Host permissions | https://keep.google.com/*, https://chat.deepseek.com/* |
| Content scripts | content_keep.js (keep.google.com/*), content_deepseek.js (chat.deepseek.com/a/chat/s/*) |
| Background | background.js (service worker) |
| Action | default_title "KEEP-X Bridge" |

## Declencheur

Toute mention de : 'keep-x', 'extension keep', 'extraction notes keep', 'google keep bridge', 'keep deepseek inject'.

## Contraintes

- **Attach-only** : cible CDP sur `https://keep.google.com/*` ou `https://chat.deepseek.com/*` (port 9222, Profil 2 authentifié).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Surface privée** : Keep et DeepSeek nécessitent authentification.
- **Extraction + injection** : lit les notes Keep et les injecte dans les conversations DeepSeek.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet cible
- `SOURCE` : `keep` ou `deepseek` (cible de l'opération)
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- Contenu des notes Keep extraites ou injectées.

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-keep-x\`
- Content scripts : `content_keep.js`, `content_deepseek.js`
- Skill lié : `cdp-deepseek-navigation`

## IntentHash

`0xSKILL_CDP_EXT_KEEP_X_20261124`

## Version

1.0.0
