---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_EXT_SHARD_OMNIVISION_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-ext-shard-omnivision/SKILL.md
---

# Skill - cdp-ext-shard-omnivision

## Objectif

Reference et documente l'extension Chromium **ENV6 Shard Omnivision** (manifest v3). Tableau de bord d'observabilité passive pour les shards ENV6 A-H, ciblant `http://127.0.0.1:8243/*` avec popup et sidePanel.

## URL / cible

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-shard-omnivision\`
- Cible hôte : `http://127.0.0.1:8243/*` (observabilité shards ENV6)
- Popup : `index.html`, Side panel : `index.html`

## Manifest (résumé)

| Champ | Valeur |
|-------|--------|
| Nom | ENV6 Shard Omnivision |
| Version | 0.1.0 |
| Manifest version | 3 |
| Permissions | sidePanel, storage |
| Host permissions | http://127.0.0.1:8243/* |
| Popup | index.html (default_popup) |
| Side panel | index.html |
| Action | default_title "Shard Omnivision" |

## Declencheur

Toute mention de : 'shard omnivision', 'extension omnivision', 'observabilite env6', 'shards a-h', 'port 8243'.

## Contraintes

- **Attach-only** : cible CDP sur une page localhost (port 9222).
- **Zéro script inline** : tout passe par ce skill canonique.
- **Service local** : nécessite le service d'observabilité sur `http://127.0.0.1:8243`.
- **Profil 2 obligatoire** : Chromium Profil 2.
- **Observabilité passive** : pas d'injection, lecture uniquement du dashboard shards.

## Entrees

- `WS_URL` : URL WebSocket CDP de l'onglet Omnivision
- `API_URL` : `http://127.0.0.1:8243/*`
- Bibliothèques : `websockets`, `json`, `asyncio`

## Sorties

- Preuve brute : timestamp UTC, hash SHA-256, longueur, URL verifiée.
- État des shards ENV6 A-H depuis le dashboard.

## Références

- Extension : `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-shard-omnivision\`
- Règle territoire : `chromium-profile2-territory-respect.md`

## IntentHash

`0xSKILL_CDP_EXT_SHARD_OMNIVISION_20261124`

## Version

1.0.0
