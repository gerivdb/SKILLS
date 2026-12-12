---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_PROFILE_MANAGER_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-profile-manager/SKILL.md
---

# Skill - cdp-ext-profile-manager

## Objectif

Reference et documente l'extension Chromium **GERIVDB Profile Manager Cockpit** (manifest v3). Cockpit UI pour l'API Profile Manager (Master-to-Clone clones), ciblant `http://127.0.0.1:8244/*` avec sidePanel.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-profile-manager\`
- Cible hôte : `http://127.0.0.1:8244/*` (API Profile Manager locale)
- Side panel : `index.html`

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | GERIVDB Profile Manager Cockpit |
| Version | 1.0.0 |
| Manifest version | 3 |
| Permissions | sidePanel |
| Host permissions | http://127.0.0.1:8244/* |
| Side panel | index.html |
| Background | background.js (service worker) |
| Action | default_title "Profile Manager" |

## Declencheur

Toute mention de : 'profile manager', 'extension profile', 'cockpit profile', 'master-to-clone', 'port 8244'.

## Contraintes

- **Attach-only** : cible CDP sur une page localhost (port 9222).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Service local** : nécessite l'API Profile Manager démarrée sur `http://127.0.0.1:8244`.
- **Profil 2 obligatoire** : Chromium Profil 2.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet Profile Manager
- `API_URL` : `http://127.0.0.1:8244/*`
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- État du cockpit UI et des clones Master-to-Clone.

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-profile-manager\`
- Background : `background.js`
- Règle territoire : `chromium-profile2-territory-respect.md`

## IntentHash

`0xSKILL_CDP_EXT_PROFILE_MANAGER_20261124`

## Version

1.0.0
