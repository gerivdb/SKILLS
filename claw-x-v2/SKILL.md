---
type: SKILL
version: 2.0.0
status: active
date: "2026-12-01"
intent_hash: 0xCLAW_X_V2_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/claw-x-v2/SKILL.md
path: claw-x-v2
name: claw-x-v2
description: "Daemon d'orchestration CLAW-X v2.0.0 sur CDP — point d'entrée unique pour toutes les actions claws, unkernel_runner, DOM Bridge et synchronisation IDB. Contrat de non-pollution conversationnelle avec garde-fou pré-envoi et en-tête d'identité shard H."
trigger: claw_x_v2
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: claw-x-v2-001
timestamp: "2026-12-01T02:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-CLAW-X-V2-001"
---

# claw-x-v2

## Objectif

Daemon d'orchestration CLAW-X v2.0.0 exposant toutes les commandes des claws, unkernel_runner.py et le DOM Bridge comme routes/actions sur le port CDP 127.0.0.1:9222 (Profil 2), en conservant la boucle HOTL et la trace SHA-256/UTC.

## Déclencheur

`claw_x_v2` — toute action d'orchestration CLAW-X v2.0.0 (claw_status, claw_screenshot, claw_wal_export, claw_replay, unkernel_runner, health, et toutes les actions DOM Bridge / IDB).

## Prérequis

- Port CDP 127.0.0.1:9222 accessible (Profil 2, ENV2)
- Onglet Gemini contenant le fragment `#clawx-dombridge-kilo2` pour les actions CDP
- Fichiers `cdp_gateway_kilo.py`, `dom_bridge_adapter.py`, `idb_sync.py`, `dom_bridge_envelope.py` présents

## Routes/actions exposées

### Catégorie 1 — Claws locaux
| Action | Description |
|--------|-------------|
| `claw_status` | Test contrôlé unique sur cible Gemini/DeepSeek/Qwen |
| `claw_screenshot` | Capture d'écran CDP horodatée UTC |
| `claw_wal_export` | Export WAL append-only depuis clawx_memory |
| `claw_replay` | Rejeu séquentiel d'entrées enregistrées |
| `unkernel_runner` | Exécution locale légère via unkernel.wasm (Node 24.7.0) |

### Catégorie 2 — Pont DOM Bridge (Axe 6)
| Action | Description |
|--------|-------------|
| `claw_status_dom_bridge` | État du pont DOM Bridge |
| `claw_inject_dom_bridge` | Injection de prompt via DOM Bridge (enveloppe + anti-écho) |
| `claw_extract_dom_bridge` | Extraction DOM stabilisée via DOM Bridge |
| `claw_ack_dom_bridge` | Acquittement de message DOM Bridge (anti-écho) |
| `dom_bridge_stats` | Statistiques du garde-fou anti-boucle d'écho |

### Catégorie 3 — Synchronisation IDB (Axe 7)
| Action | Description |
|--------|-------------|
| `idb_ensure_schema` | Garantit le schéma IndexedDB partagé (clawx_shared_db v1) |
| `idb_sync_write` | Écriture atomique dans clawx_memory (hash SHA-256 + UTC) |
| `idb_sync_read` | Lecture filtrée par corridor depuis IndexedDB |
| `idb_sync_ack` | Acquittement d'enregistrement IDB (anti-renvoi multiple) |
| `idb_detect_drift` | Détection des écarts de synchronisation local ↔ IDB |
| `idb_stats` | Statistiques de synchronisation IDB |

### Catégorie 4 — Santé
| Action | Description |
|--------|-------------|
| `health` | Vérification disponibilité port CDP 9222 |

## Contrat de non-pollution (recommandé par Gemini)

- **Garde-fou pré-envoi** : avant toute action CDP, vérification que l'onglet contient le fragment `#clawx-dombridge-kilo2` et que le port CDP est accessible
- **En-tête d'identité** : `INSTANCE=shard_H FRAGMENT=#clawx-dombridge-kilo2 CORRIDOR_LOGIC=bae6bd6aab4e9ecf`
- **Zéro injection croisée** : interdiction formelle d'injecter sur le fragment d'une autre instance
- **Rejet explicite** : `exit_code != 0` si le fragment est absent ou altéré, aucun envoi silencieux
- **Journalisation UTC** : horodatage à la seconde pour chaque trace

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\claw-x-v2/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\cdp_gateway_kilo.py` |
