---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_EXTENSION_CLI_API_FRAMEWORK_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/extension-cli-api-framework/SKILL.md
---

# Skill - extension-cli-api-framework

## Objectif

Définir l'architecture standardisée **CLI ou API** pour chaque extension Chromium (MV3) de l'écosystème gerivdb. Chaque extension expose soit :
- Une **interface CLI** (commandes shell exécutables localement), soit
- Une **interface API** (endpoints HTTP/WebSocket exposés localement)

Chaque primitive d'extension (commande CLI ou endpoint API) est encapsulée dans un **skill canonique dédié**, permettant une orchestration reproductible et traçable.

## Architecture de référence

```
┌─────────────────────────────────────────────────────────────┐
│                    ECOSYSTÈME GERIVDB                       │
│  Extensions Chromium (MV3)  →  CLI ou API  →  Skills        │
│                                                            │
│  chromium-dom-bridge   →  postMessage API  →  cdp-ext-*     │
│  chromium-proxy-v2     →  WebSocket :8796  →  cdp-ext-*     │
│  chrome-ext-env6-bridge→  SidePanel API    →  cdp-ext-*     │
│  chrome-ext-keep-x     →  Keep API         →  cdp-ext-*     │
│  chrome-ext-profile-manager → HTTP :8244   →  cdp-ext-*     │
│  chrome-ext-shard-omnivision → HTTP :8243  →  cdp-ext-*     │
│  deploy/extensions/GEM-X → HTTP :8810      →  cdp-ext-*     │
│  deploy/extensions/QWX   → HTTP :8810      →  cdp-ext-*     │
│  QWX (source)            → HTTP :8810      →  cdp-ext-*     │
│  sidekeep-x              → declarativeNetRequest → cdp-ext-*│
│  DEEP-X/chrome           → HTTP :8810      →  cdp-ext-*     │
│  deepseek-exporter-upstream/chrome → Export API → cdp-ext-* │
└─────────────────────────────────────────────────────────────┘
```

## Convention de nommage des skills

Chaque primitive d'extension fait l'objet d'un skill canonique nommé :

```
cdp-ext-<nom_extension>-<primitive>
```

Exemples :
- `cdp-ext-dom-bridge-inject-prompt`
- `cdp-ext-proxy-v2-send-websocket`
- `cdp-ext-profile-manager-list-clones`
- `cdp-ext-gem-x-get-status`

## Format de skill canonique

Chaque skill d'extension doit contenir :

1. **Frontmatter** : `type: SKILL`, `version`, `status`, `date`, `intent_hash`, `layer`, `author`, `source_repo`, `source_path`
2. **Objectif** : description de la primitive
3. **Interface** : `CLI` ou `API`, avec endpoint ou commande
4. **Entrées** : paramètres requis
5. **Sorties** : preuve brute (timestamp UTC, hash SHA-256, longueur, URL/endpoint)
6. **Contraintes** : Profil 2 obligatoire, attach-only, zéro script inline
7. **Référence** : lien vers l'extension et le M3-TREE-ADR

## Règles obligatoires

- **Une primitive = un skill** : chaque commande CLI ou endpoint API fait l'objet d'un skill dédié
- **Preuve brute** : chaque exécution produit un hash SHA-256, timestamp UTC, et URL/endpoint vérifié
- **Profil 2** : Chromium Profil 2 authentifié requis pour les extensions ciblant des services web
- **Attach-only** : se connecter à une cible CDP existante (port 9222)
- **Zéro script inline** : tout passe par le skill canonique

## IntentHash

`0xSKILL_EXTENSION_CLI_API_FRAMEWORK_20261124`

## Version

1.0.0
