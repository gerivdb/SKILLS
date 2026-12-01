---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_HISTORY_ANALYZER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-history-analyzer/SKILL.md
path: dax-loop-history-analyzer
name: dax-loop-history-analyzer
description: "Analyse l'historique des boucles pour détecter les patterns cycliques récurrents."
trigger: dax_loop_history_analyzer
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-history-analyzer-001
timestamp: "2026-11-30T06:42:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-HISTORY-ANALYZER-001"
---

# dax-loop-history-analyzer

## Objectif

Analyser l'historique des boucles pour détecter les patterns cycliques récurrents (même message répété, même heure de rupture, même type d'erreur).

## Déclencheur

`dax_loop_history_analyzer` — analyse périodique de l'historique des boucles d'ingénierie.

## Prérequis

- Historique des envois et réponses

## GESTE (séquence atomique)

### GESTE-1 — Analyser les patterns

Scanner l'historique pour détecter: même message répété à différentes heures, même type de rupture récurrente, même heure de défaillance.

### GESTE-2 — Rapport d'analyse

Produire un rapport listant les patterns détectés avec fréquence et recommandation.

## Règles d'or

- L'analyse doit être basée sur l'historique complet
- Les patterns récurrents doivent être identifiés et signalés
- Le rapport doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:42:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_HISTORY_ANALYZER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-history-analyzer/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-history-analyzer/dax_loop_history_analyzer.py` |
