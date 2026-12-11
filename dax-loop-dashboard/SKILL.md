---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_DASHBOARD_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-dashboard/SKILL.md
path: dax-loop-dashboard
name: dax-loop-dashboard
description: "Vue d'état des boucles : en cours, rompues, réparées, avec horodatages et hashes."
trigger: dax_loop_dashboard
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-dashboard-001
timestamp: "2026-11-30T06:43:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-DASHBOARD-001"
---

# dax-loop-dashboard

## Objectif

Fournir une vue d'état des boucles : en cours, rompues, réparées, avec horodatages et hashes SHA-256.

## Déclencheur

`dax_loop_dashboard` — génération d'un tableau de bord des boucles d'ingénierie.

## Prérequis

- Fichiers de preuve dans `dax_captures/`

## GESTE (séquence atomique)

### GESTE-1 — Générer le tableau de bord

Compiler tous les fichiers de preuve en un tableau de bord avec statut de chaque boucle.

## Règles d'or

- Le tableau de bord doit inclure tous les boucles actives
- Les horodatages et hashes doivent être inclus
- Le tableau de bord doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:43:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_DASHBOARD_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-dashboard/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-dashboard/dax_loop_dashboard.py` |
