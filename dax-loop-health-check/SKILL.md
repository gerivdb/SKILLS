---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_HEALTH_CHECK_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-health-check/SKILL.md
path: dax-loop-health-check
name: dax-loop-health-check
description: "Contrôle santé du système de boucle : détecte les problèmes de boucles actives, de ruptures non réparées, de cycles infinis."
trigger: dax_loop_health_check
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-health-check-001
timestamp: "2026-11-30T06:44:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-HEALTH-CHECK-001"
---

# dax-loop-health-check

## Objectif

Contrôler la santé du système de boucle d'ingénierie : détecter les problèmes de boucles actives, de ruptures non réparées, de cycles infinis.

## Déclencheur

`dax_loop_health_check` — contrôle périodique de la santé du système de boucle.

## Prérequis

- Fichiers de preuve et journaux dans `dax_captures/`

## GESTE (séquence atomique)

### GESTE-1 — Contrôler la santé

Vérifier : boucles en cours sans réponse, ruptures non réparées, cycles infinis, déclarations prématurées.

### GESTE-2 — Rapport de santé

Produire un rapport de santé avec statut global (sain, dégradé, critique).

## Règles d'or

- Le contrôle doit couvrir tous les aspects du système de boucle
- Le rapport de santé doit être horodaté en UTC
- Un système dégradé doit être signalé

## Preuve d'exécution

- Date/heure : 2026-11-30T06:44:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_HEALTH_CHECK_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-health-check/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-health-check/dax_loop_health_check.py` |
