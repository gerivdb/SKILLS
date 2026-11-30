---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPLAY_TOOL_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-replay-tool/SKILL.md
path: dax-loop-replay-tool
name: dax-loop-replay-tool
description: "Rejoue un tour spécifique de boucle pour le debug, en réinjectant le même message et en vérifiant la réponse."
trigger: dax_loop_replay_tool
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-replay-tool-001
timestamp: "2026-11-30T06:45:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPLAY-TOOL-001"
---

# dax-loop-replay-tool

## Objectif

Rejouer un tour spécifique de boucle pour le debug, en réinjectant le même message et en vérifiant la réponse.

## Déclencheur

`dax_loop_replay_tool` — debug d'un tour spécifique de boucle d'ingénierie.

## Prérequis

- Historique des tours (messages envoyés)
- Port CDP 9222 exposé

## GESTE (séquence atomique)

### GESTE-1 — Rejouer un tour

Sélectionner un tour de l'historique, réinjecter le même message via CDP, et vérifier la réponse.

## Règles d'or

- Le rejet doit utiliser le même message que l'original
- La réponse doit être comparée à l'originale
- Le rejet doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:45:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPLAY_TOOL_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-replay-tool/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-replay-tool/dax_loop_replay_tool.py` |
