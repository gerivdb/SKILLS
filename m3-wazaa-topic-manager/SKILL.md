---
type: SKILL
name: m3-wazaa-topic-manager
version: 0.1.0
status: active
intent_hash: 0xM3_WAZAA_TOPIC_MANAGER_20261202
description: Gestionnaire de topics WAZAA M3 : synchronise et valide les topics L4-TOOLS/SKILLS/shard.{playground} dans channels.index.yaml et channels/. Chaque mise à jour de canal est tracée sur le bus WAZAA avec hash du registre.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-wazaa-topic-manager
trigger: wazaa, topic, channel, registry, validate, sync
anti_trigger: push, gh, github_actions, remote
author: kilo
references:
  - explicit-path-compliance
  - filesystem-proof-over-cli-negative
usage: python m3_wazaa_topic_manager.py --spec <topic_spec> --out <rapport_json>
---

# Manager M3 — WAZAA Topic Manager

## Rôle unique
Synchroniser et valider les topics L4-TOOLS/SKILLS/shard.{playground} dans channels.index.yaml et channels/. Chaque mise à jour de canal est tracée sur le bus WAZAA avec hash du registre.

## Interface d'entrée / sortie
- Entrée : `topic_spec` (channel, direction, schema_ref)
- Sortie : `topic_registry_status`

## Traçabilité WAZAA & preuve
Trace chaque mise à jour de canal sur le bus WAZAA avec hash du registre channels.index.yaml.

## Fichiers
- `SKILL.md` : ce document
- `m3_wazaa_topic_manager.py` : script d'exécution (à créer)

## Règles respectées
- `explicit-path-compliance` : chemins absolus uniquement
- `filesystem-proof-over-cli-negative` : preuve matérielle > preuve CLI
