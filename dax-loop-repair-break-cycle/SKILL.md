---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPAIR_BREAK_CYCLE_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-repair-break-cycle/SKILL.md
path: dax-loop-repair-break-cycle
name: dax-loop-repair-break-cycle
description: "Brisse un cycle infini de même message envoyé plusieurs fois sans réponse différente, en arrêtant l'envoi répétitif et en alertant."
trigger: dax_loop_repair_break_cycle
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-repair-break-cycle-001
timestamp: "2026-11-30T06:36:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPAIR-BREAK-CYCLE-001"
---

# dax-loop-repair-break-cycle

## Objectif

Briser un cycle infini de boucle d'ingénierie : même message envoyé plusieurs fois sans réponse différente entre deux.

## Déclencheur

`dax_loop_repair_break_cycle` — après détection d'un cycle infini par `dax-loop-cycle-detector`.

## Prérequis

- Historique des messages envoyés
- Fichiers de preuve dans `dax_captures/`

## GESTES (séquence atomique)

### GESTE-1 — Détecter le cycle

Identifier le message envoyé N fois consécutivement sans réponse différente entre deux.

### GESTE-2 — Arrêter l'envoi répétitif

Bloquer tout nouvel envoi du même message tant qu'aucune réponse différente n'a été reçue.

### GESTE-3 — Alerter

Produire une alerte avec : message répétitif, nombre de répétitions, timestamp UTC, recommandation (changer de message ou attendre intervention).

## Règles d'or

- Un cycle infini est une erreur critique, pas une réessai
- L'envoi répétitif doit être arrêté avant toute autre action
- Le bris de cycle doit être journalisé avec le message répétitif et le nombre de répétitions

## Preuve d'exécution

- Date/heure : 2026-11-30T06:36:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPAIR_BREAK_CYCLE_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-break-cycle/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-break-cycle/dax_loop_repair_break_cycle.py` |
