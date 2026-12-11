---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_COOLDOWN_ENFORCER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-cooldown-enforcer/SKILL.md
path: dax-loop-cooldown-enforcer
name: dax-loop-cooldown-enforcer
description: "Impose une pause obligatoire entre deux envois échoués, pour éviter l'envoi répétitif rapide dans une boucle d'ingénierie."
trigger: dax_loop_cooldown_enforcer
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-cooldown-enforcer-001
timestamp: "2026-11-30T06:41:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-COOLDOWN-ENFORCER-001"
---

# dax-loop-cooldown-enforcer

## Objectif

Imposer une pause obligatoire entre deux envois échoués, pour éviter l'envoi répétitif rapide dans une boucle d'ingénierie.

## Déclencheur

`dax_loop_cooldown_enforcer` — après tout envoi échoué (sans réponse), avant tout nouvel envoi.

## Prérequis

- Horodatage du dernier envoi échoué

## GESTE (séquence atomique)

### GESTE-1 — Imposer la pause

Après un envoi échoué, imposer une pause minimale (défaut: 10 secondes) avant tout nouvel envoi.

## Règles d'or

- Pause minimale: 10 secondes entre deux envois échoués
- Pas de contournement de la pause
- La pause doit être journalisée avec horodatage UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:41:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_COOLDOWN_ENFORCER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cooldown-enforcer/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cooldown-enforcer/dax_loop_cooldown_enforcer.py` |
