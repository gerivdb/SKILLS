---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-01"
intent_hash: 0xIDB_SYNC_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/idb-sync/SKILL.md
path: idb-sync
name: idb-sync
description: "Synchronisation incrémentale clawx_memory (IndexedDB) — Axe 7 CLAW-X v2.0.0. Écriture atomique avec upsert, lecture filtrée par corridor, acquittement d'état (ACK), détection d'écarts de synchronisation, export WAL append-only avec hash SHA-256 par ligne."
trigger: idb_sync
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: idb-sync-001
timestamp: "2026-12-01T02:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-IDB-SYNC-001"
---

# idb-sync

## Objectif

Permettre la synchronisation incrémentale non bloquante des entrées de mémoire IndexedDB (clawx_memory) par corridor, avec :
- Acquittement d'état (ACK) pour éviter les renvois multiples
- Filtrage différentiel (seuls les enregistrements nouveaux sont synchronisés)
- Export WAL append-only vérifié sur disque (hash SHA-256 par ligne)
- Détection et journalisation des écarts de synchronisation

## Déclencheur

`idb_sync` — toute action de synchronisation IndexedDB (écriture, lecture, acquittement, détection de drift).

## Prérequis

- Port CDP 127.0.0.1:9222 accessible (Profil 2, ENV2)
- Onglet Gemini contenant le fragment `#clawx-dombridge-kilo2`
- Base de données IndexedDB `clawx_shared_db` (version 1) avec object store `clawx_memory`

## Schéma IndexedDB partagé

| Élément | Valeur |
|---------|--------|
| Base de données | `clawx_shared_db` |
| Version | 1 |
| Object store | `clawx_memory` |
| Index | `corridor`, `utc_second`, `ack` |
| Clé d'unicité | `[corridor, utc_second]` |

## Format d'enregistrement

```json
{
  "corridor": "bae6bd6aab4e9ecf",
  "utc_second": "2026-12-01T02:40:00Z",
  "sha256": "<hash du contenu>",
  "payload_ref": "<référence vers le payload original>",
  "reply": "<texte de la réponse>",
  "exit_code": 0,
  "source": "claw-x|dom-bridge|other",
  "ack": false,
  "ack_at": null
}
```

## Actions exposées

| Action | Description |
|--------|-------------|
| `idb_ensure_schema` | Garantit que le schéma IndexedDB partagé existe |
| `idb_sync_write` | Écriture atomique dans clawx_memory avec hash SHA-256 |
| `idb_sync_read` | Lecture filtrée par corridor depuis IndexedDB |
| `idb_sync_ack` | Acquittement d'enregistrement IDB (anti-renvoi multiple) |
| `idb_detect_drift` | Détection des écarts de synchronisation local ↔ IDB |
| `idb_stats` | Statistiques de synchronisation IDB |

## Contrat de non-pollution

- Garde-fou pré-envoi obligatoire avant toute action CDP
- En-tête d'identité explicite sur chaque opération
- Registre des entrées déjà acquittées (anti-renvoi multiple) avec TTL

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\idb-sync/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\idb_sync.py` |
