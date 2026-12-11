---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_DEEP_X_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-deep-x/SKILL.md
---

# Skill - cdp-ext-deep-x

## Objectif

Reference et documente l'extension Chromium **DEEP-X** (manifest v3). Fork souverain de DeepSeek Exporter pour l'écosystème gerivdb — export Markdown/JSON/TXT avec fallback anti-vide. Cible `https://chat.deepseek.com/*` et `http://127.0.0.1:8810/*` avec popup et content scripts (jszip, utils, content, m3-thin).

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L4-TOOLS\DEEP-X\chrome\`
- Cible hôte : `https://chat.deepseek.com/*` + `http://127.0.0.1:8810/*`
- Popup : `popup.html`, Action avec icône

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | DEEP-X |
| Version | 0.4.4 |
| Manifest version | 3 |
| Permissions | activeTab, storage, scripting, tabs, downloads |
| Host permissions | https://chat.deepseek.com/*, http://127.0.0.1:8810/* |
| Content scripts | jszip.min.js, utils.js, content.js, m3-thin.js + content.css sur chat.deepseek.com/* |
| Background | background.js (service worker) |
| Web accessible resources | utils.js, content.js, background.js, popup.html, popup.js, popup-theme.js |

## Declencheur

Toute mention de : 'deep-x', 'extension deep-x', 'export deepseek', 'markdown json txt export', 'm3-thin'.

## Contraintes

- **Attach-only** : cible CDP sur `https://chat.deepseek.com/*` (port 9222, Profil 2 authentifié).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Surface privée** : DeepSeek nécessite authentification (Google/GitHub).
- **Export** : conversion des conversations DeepSeek en Markdown/JSON/TXT avec fallback anti-vide.
- **Downloads** : permission de téléchargement pour l'export de fichiers.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet DeepSeek
- `FORMAT` : `markdown` | `json` | `txt` (format d'export)
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- Contenu exporté de la conversation DeepSeek.

## Références

- Extension : `D:\DO\WEB\TOOLS\L4-TOOLS\DEEP-X\chrome\`
- Content script : `content.js`, `m3-thin.js`, `utils.js`
- Background : `background.js`
- Popup : `popup.html`
- Skill lié : `cdp-deepseek-navigation`

## IntentHash

`0xSKILL_CDP_EXT_DEEP_X_20261124`

## Version

1.0.0
