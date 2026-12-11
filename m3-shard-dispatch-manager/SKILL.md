---
type: SKILL
name: m3-shard-dispatch-manager
version: 0.1.0
status: active
intent_hash: 0xM3_SHARD_DISPATCH_MANAGER_20261202
description: Gestionnaire de dispatch de shard M3 : ordonne les requêtes/réponses de shard entre gemini, qwen, deepseek et le cycle P1-P7. Publie un ack sur le bus WAZAA après chaque dispatch.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-shard-dispatch-manager
trigger: shard, dispatch, route, playground, ack, cycle_id
anti_trigger: push, gh, github_actions, remote
author: kilo
references:
  - contract_m3.json
  - rule-dom-empiricism
  - explicit-path-compliance
usage: python m3_shard_dispatch_manager.py --req <shard_dispatch_req_json> --out <shard_dispatch_ack_json>
---

# Manager M3 — Shard Dispatch Manager

## Rôle unique
Ordonner les requêtes/réponses de shard entre les playgrounds (gemini, qwen, deepseek) et le cycle P1-P7.

## Interface d'entrée / sortie
- Entrée : `shard_dispatch_req` (playground, cycle_id, phase, payload_ref)
- Sortie : `shard_dispatch_ack` (playground, cycle_id, phase, status, utc, sha256)

## Traçabilité WAZAA & preuve
Publie/consomme sur `L4-TOOLS/SKILLS/shard.{playground}` avec utc et sha256 (`hashlib`).

## Fichiers
- `SKILL.md` : ce document
- `contract_m3.json` : contrat d'interface commun
- `m3_shard_dispatch_manager.py` : script d'exécution (à créer)

## Règles respectées
- `explicit-path-compliance` : chemins absolus uniquement
- `filesystem-proof-over-cli-negative` : preuve matérielle > preuve CLI
- `git-atomic-commit` : 1 livrable = 1 commit
