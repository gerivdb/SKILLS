---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-01"
intent_hash: 0xCDP_PREFLIGHT_GUARD_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/cdp-preflight-guard/SKILL.md
path: cdp-preflight-guard
name: cdp-preflight-guard
description: "Garde-fou pré-envoi CDP (contrat de non-pollution conversationnelle recommandé par Gemini). Vérifie avant tout envoi CDP que le port 9222 est accessible, que l'onglet cible contient le fragment dédié de l'instance, et que le corridor logique correspond. Rejet explicite (exit_code != 0) si pré-condition non remplie."
trigger: cdp_preflight
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: cdp-preflight-guard-001
timestamp: "2026-12-01T02:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-CDP-PREFLIGHT-GUARD-001"
---

# cdp-preflight-guard

## Objectif

Garde-fou pré-envoi pour toutes les actions CDP. Avant tout envoi de message via CDP (port 127.0.0.1:9222, Profil 2, ENV2), vérifie :
1. Le port CDP est accessible
2. L'onglet cible contient le fragment dédié de l'instance (`#clawx-dombridge-kilo2` pour Kilo shard H)
3. Le corridor logique correspond (`bae6bd6aab4e9ecf`)

En cas de non-respect, retourne `exit_code != 0` sans aucun envoi.

## Déclencheur

`cdp_preflight` — toute vérification préalable avant envoi CDP.

## Prérequis

- Port CDP 127.0.0.1:9222 accessible
- Onglet cible contenant le fragment dédié de l'instance

## Contrat de non-pollution (recommandé par Gemini)

- **Vérification avant chaque envoi** : pré-condition bloquante juste avant insertion et clic d'envoi
- **Contrôle de window.location.href / window.location.hash** : doit correspondre exactement au fragment dédié
- **En-tête d'identité** : `INSTANCE=shard_H FRAGMENT=#clawx-dombridge-kilo2 CORRIDOR_LOGIC=bae6bd6aab4e9ecf`
- **Rejet immédiat** si le fragment dédié disparaît ou change : `exit_code != 0`, aucun envoi, aucune réécriture silencieuse du fragment d'une autre instance
- **Journalisation** : écart avec horodatage UTC à la seconde

## Utilisation

```python
from cdp_gateway_kilo import verify_pre_send
result = verify_pre_send("#clawx-dombridge-kilo2")
if not result["ok"]:
    # Rejet : exit_code != 0, aucun envoi
    raise SystemExit(result["exit_code"])
```

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-preflight-guard/SKILL.md` |
| Script (intégré) | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\cdp_gateway_kilo.py` |
| Script (intégré) | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\dom_bridge_adapter.py` |
| Script (intégré) | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\idb_sync.py` |
