---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_CYCLE_PREVENTER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-cycle-preventer/SKILL.md
path: dax-loop-cycle-preventer
name: dax-loop-cycle-preventer
description: "Interdit l'envoi d'un même message plusieurs fois sans réponse différente entre deux, pour prévenir les erreurs cycliques de boucle d'ingénierie."
trigger: dax_loop_cycle_preventer
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-cycle-preventer-001
timestamp: "2026-11-30T06:39:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-CYCLE-PREVENTER-001"
---

# dax-loop-cycle-preventer

## Objectif

Interdire l'envoi d'un même message plusieurs fois sans réponse différente entre deux, pour prévenir les erreurs cycliques de boucle d'ingénierie.

## Déclencheur

`dax_loop_cycle_preventer` — avant tout envoi de message via CDP, pour vérifier que le même message n'a pas déjà été envoyé sans réponse différente.

## Prérequis

- Historique des messages envoyés dans la session actuelle
- Fichiers de preuve dans `dax_captures/`

## GESTE (séquence atomique)

### GESTE-1 — Vérifier l'unicité du message

Avant tout envoi, vérifier que le message n'a pas déjà été envoyé sans réponse différente entre deux. Si le même hash de message apparaît déjà sans réponse intermédiaire, bloquer l'envoi.

## Règles d'or

- Même message envoyé 2x sans réponse différente = blocage immédiat
- Pas de réessai automatique du même message
- Le blocage doit être journalisé avec horodatage UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:39:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_CYCLE_PREVENTER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cycle-preventer/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cycle-preventer/dax_loop_cycle_preventer.py` |
