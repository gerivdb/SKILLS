---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_TURN_TRACKER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-turn-tracker/SKILL.md
path: dax-loop-turn-tracker
name: dax-loop-turn-tracker
description: "Suit les tours envoyés/répondus, détecte le désalignement entre envois et réponses dans une boucle d'ingénierie."
trigger: dax_loop_turn_tracker
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-turn-tracker-001
timestamp: "2026-11-30T06:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-TURN-TRACKER-001"
---

# dax-loop-turn-tracker

## Objectif

Suivre les tours envoyés/répondus, détecter le désalignement entre envois et réponses dans une boucle d'ingénierie.

## Déclencheur

`dax_loop_turn_tracker` — à chaque tour de boucle, pour suivre l'état d'envoi/réponse.

## Prérequis

- Historique des envois et réponses

## GESTE (séquence atomique)

### GESTE-1 — Suivre les tours

Enregistrer chaque tour avec : message envoyé, timestamp d'envoi, réponse reçue (ou absence), timestamp de réponse, hash SHA-256 de la réponse.

### GESTE-2 — Détecter le désalignement

Si le nombre d'envois dépasse le nombre de réponses de plus de 1, signaler un désalignement (envoi sans réponse correspondante).

## Règles d'or

- Chaque envoi doit avoir une réponse correspondante (ou un timeout documenté)
- Le désalignement doit être détecté et signalé
- Le suivi doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:40:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_TURN_TRACKER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-turn-tracker/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-turn-tracker/dax_loop_turn_tracker.py` |
