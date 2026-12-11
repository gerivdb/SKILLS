---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_MONITOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-monitor/SKILL.md
path: dax-loop-monitor
name: dax-loop-monitor
description: "Surveillance continue des boucles actives d'ingénierie, détecte les boucles en cours, rompues et réparées."
trigger: dax_loop_monitor
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-monitor-001
timestamp: "2026-11-30T06:43:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-MONITOR-001"
---

# dax-loop-monitor

## Objectif

Surveiller en continu les boucles d'ingénierie actives, détecter les boucles en cours, rompues et réparées.

## Déclencheur

`dax_loop_monitor` — surveillance continue des boucles d'ingénierie.

## Prérequis

- Fichiers de preuve dans `dax_captures/`

## GESTE (séquence atomique)

### GESTE-1 — Surveiller les boucles actives

Scanner les fichiers de preuve pour identifier les boucles en cours (envoi sans lecture), rompues (déclaration sans preuve) et réparées (lecture présente).

### GESTE-2 — Rapport de surveillance

Produire un rapport listant toutes les boucles avec leur statut.

## Règles d'or

- La surveillance doit être continue ou périodique
- Le rapport doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:43:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_MONITOR_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-monitor/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-monitor/dax_loop_monitor.py` |
