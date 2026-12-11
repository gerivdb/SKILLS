---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_DIFF_TOOL_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-diff-tool/SKILL.md
path: dax-loop-diff-tool
name: dax-loop-diff-tool
description: "Diff entre deux tours consécutifs pour détecter la stagnation de DOM et les erreurs cycliques."
trigger: dax_loop_diff_tool
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-diff-tool-001
timestamp: "2026-11-30T06:45:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-DIFF-TOOL-001"
---

# dax-loop-diff-tool

## Objectif

Effectuer un diff entre deux tours consécutifs pour détecter la stagnation de DOM et les erreurs cycliques.

## Déclencheur

`dax_loop_diff_tool` — comparaison de deux tours consécutifs de boucle d'ingénierie.

## Prérequis

- Deux captures DOM consécutives

## GESTE (séquence atomique)

### GESTE-1 — Effectuer le diff

Comparer les deux captures DOM et identifier les différences (ajouts, suppressions, modifications).

## Règles d'or

- Le diff doit identifier précisément les différences
- Une absence de différence indique une stagnation (boucle statique)
- Le diff doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:45:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_DIFF_TOOL_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-diff-tool/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-diff-tool/dax_loop_diff_tool.py` |
