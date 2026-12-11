---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_CAPTURE_CDP_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-capture-cdp/SKILL.md
path: dax-capture-cdp
name: dax-capture-cdp
description: "Capture de preuve DOM via CDP (port 9222) sur onglet cible, avec hash SHA-256, horodatage UTC et écriture dans dax_captures/. Sert de base probante au registre DAX (WAL 0x243)."
trigger: dax_capture_cdp
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-capture-cdp-001
timestamp: "2026-11-30T05:20:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-CAPTURE-CDP-001"
---

# dax-capture-cdp

## Objectif

Capturer le DOM d'un onglet Chrome/Chromium via le Chrome DevTools Protocol (CDP, port 9222), produire une preuve brute verbatim (`.dom.html` + `.preuve.json`) avec hash SHA-256, longueur, horodatage UTC, et l'écrire dans `dax_captures/` pour alimenter le registre DAX.

Ce skill remplace l'exécution inline de `dax_capture_cdp.py` sans traçabilité : il définit le contrat canonique de capture et d'enregistrement de preuve.

## Déclencheur

Avant toute capture CDP de preuve destinée au registre DAX :
- `dax_capture_cdp` — capture DOM sur onglet Gemini/DeepSeek/Qwen
- Preuve de transition de tour (before/after)
- Répétabilité N essais sur même onglet

## Prérequis

- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur `127.0.0.1` (`http://127.0.0.1:9222/json/version` répond)
- Python 3.x avec module `websocket`
- Répertoire `dax_captures/` accessible en écriture

## GESTES (séquence atomique)

### GESTE-1 — Preflight CDP (port 9222)

```
GET http://127.0.0.1:9222/json/version
Timeout: 5s
Résultat attendu : JSON avec Browser, Protocol-Version, User-Agent
```

### GESTE-2 — Sélection de l'onglet cible

```
GET http://127.0.0.1:9222/json/list
Filtrer : type == "page" ET (url contient <fragment> OU title contient <fragment>)
Sélectionner le premier onglet correspondant
```

### GESTE-3 — Capture DOM via WebSocket CDP

```
WS connect : webSocketDebuggerUrl de l'onglet
CDP : Runtime.enable, DOM.enable
CDP : Runtime.evaluate "document.body.outerHTML", returnByValue: true, awaitPromise: true
Extraire body_val, calculer dom_hash_sha256, dom_length
```

### GESTE-4 — Écriture des preuves

Écrire dans `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_captures/` :
- `dax_<timestamp>_<safe_url>.dom.html` — DOM brut verbatim
- `dax_<timestamp>_<safe_url>.preuve.json` — métadonnées (wal, capture_type, tab_id, target_url, window_location, title, timestamp_utc, dom_hash_sha256, dom_length, source, note)

## Règles d'or

- Le DOM cité doit être restitué textuellement, entre triple backticks, avec hash SHA-256 (règle Verbatim Fidelity)
- Aucune paraphrase du contenu DOM
- Horodatage UTC obligatoire (`ToUniversalTime().ToString("o")`)
- Timeout global strict : 30 secondes max par capture
- Échec = lever une erreur, ne pas déclarer succès sans preuve

## Preuve d'exécution

- Date/heure : 2026-11-30T05:07:43Z (exécution ENV2 validée)
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_CAPTURE_CDP_20261130
- Exemple de preuve : `dax_captures/dax_20261130T050743Z_https_gemini.google.com_u_0_app_0fb69c84af1bacfb#1c051e758f6.preuve.json`

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Script principal | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_capture_cdp.py` |
| Répertoire preuves | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_captures/` |
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-capture-cdp/SKILL.md` |
