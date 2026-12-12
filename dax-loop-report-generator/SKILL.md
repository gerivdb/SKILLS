---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPORT_GENERATOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-report-generator/SKILL.md
path: dax-loop-report-generator
name: dax-loop-report-generator
description: "Rapport synthétique des ruptures et réparations de boucle, avec horodatages et hashes SHA-256."
trigger: dax_loop_report_generator
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-report-generator-001
timestamp: "2026-11-30T06:44:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPORT-GENERATOR-001"
---

# dax-loop-report-generator

## Objectif

Produire un rapport synthétique des ruptures et réparations de boucle, avec horodatages et hashes SHA-256.

## Déclencheur

`dax_loop_report_generator` — génération d'un rapport de boucle d'ingénierie.

## Prérequis

- Fichiers de preuve et journaux de réparation dans `dax_captures/`

## GESTE (séquence atomique)

### GESTE-1 — Générer le rapport

Compiler les ruptures détectées, les réparations effectuées et les échecs en un rapport synthétique.

## Règles d'or

- Le rapport doit inclure toutes les ruptures et réparations
- Les horodatages et hashes doivent être inclus
- Le rapport doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:44:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPORT_GENERATOR_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-report-generator/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-report-generator/dax_loop_report_generator.py` |
