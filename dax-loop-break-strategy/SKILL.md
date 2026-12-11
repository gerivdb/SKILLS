---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_BREAK_STRATEGY_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-break-strategy/SKILL.md
path: dax-loop-break-strategy
name: dax-loop-break-strategy
description: "Définit la stratégie de bris de cycle selon le type d'erreur détectée (rupture, cycle infini, silence, déclaration prématurée)."
trigger: dax_loop_break_strategy
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-break-strategy-001
timestamp: "2026-11-30T06:42:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-BREAK-STRATEGY-001"
---

# dax-loop-break-strategy

## Objectif

Définir la stratégie de bris de cycle selon le type d'erreur détectée (rupture, cycle infini, silence, déclaration prématurée).

## Déclencheur

`dax_loop_break_strategy` — après détection d'un type de rupture spécifique, pour choisir la stratégie de bris appropriée.

## Prérequis

- Type de rupture détectée (rupture, cycle, silence, prématurée)

## GESTE (séquence atomique)

### GESTE-1 — Choisir la stratégie

Selon le type de rupture:
- Rupture (envoi sans lecture): relire la réponse
- Cycle infini (même message): changer de message ou attendre
- Silence (pas de réponse): attendre ou changer de canal
- Déclaration prématurée: bloquer et exiger une preuve de lecture

## Règles d'or

- Chaque type de rupture a sa stratégie de bris spécifique
- La stratégie doit être documentée et appliquée de manière cohérente
- Le choix de stratégie doit être journalisé avec UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:42:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_BREAK_STRATEGY_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-break-strategy/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-break-strategy/dax_loop_break_strategy.py` |
