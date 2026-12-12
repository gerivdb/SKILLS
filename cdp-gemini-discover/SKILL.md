---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_GEMINI_DISCOVER_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-gemini-discover/SKILL.md
---

# Skill - cdp-gemini-discover

## Objectif

Découvrir la cible CDP gemini.google.com exposée sur le port 9222 (vrai Profil 2 authentifié, mode attach-only). Retourne l'ID de cible et l'URL WebSocket pour les skills suivants (`cdp-gemini-inject`, `cdp-gemini-send`, `cdp-gemini-read`).

## Déclencheur

Toute mention de : 'découvrir cible CDP', 'gemini target 9222', 'attach CDP gemini', 'trouver target gemini'.

## Contraintes

- **Attach-only** : se connecter uniquement à une instance déjà exposée. Interdit de lancer Chrome/Chromium.
- **Profil 2 uniquement** : utilisation exclusive du Profil 2 authentifié.
- **Zéro script inline** : tout doit passer par ce skill canonique.

## Entrées

- CDP `http://127.0.0.1:9222/json` (liste des cibles actives)
- Bibliothèque standard Python (`urllib`, `json`)

## Procédure

1. Interroger `http://127.0.0.1:9222/json`
2. Filtrer les cibles dont l'URL contient `gemini.google.com`
3. Retourner la première cible trouvée avec son `id` et son `webSocketDebuggerUrl`
4. Si aucune cible → erreur explicite, pas de fallback automatique

## Sortie

```
[OK] Cible Gemini : <id> | <url>
```

## Références

- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\chromium-runtime-invariants.md`
- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\skill-citizen-prealable.md`

## IntentHash

`0xSKILL_CDP_GEMINI_DISCOVER_20261124`

## Version

1.0.0
