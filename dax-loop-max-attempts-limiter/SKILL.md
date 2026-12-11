---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_MAX_ATTEMPTS_LIMITER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-max-attempts-limiter/SKILL.md
path: dax-loop-max-attempts-limiter
name: dax-loop-max-attempts-limiter
description: "Limite le nombre d'envois sans réponse avant arrêt, pour prévenir les boucles infinies de relance."
trigger: dax_loop_max_attempts_limiter
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-max-attempts-limiter-001
timestamp: "2026-11-30T06:41:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-MAX-ATTEMPTS-LIMITER-001"
---

# dax-loop-max-attempts-limiter

## Objectif

Limiter le nombre d'envois sans réponse avant arrêt, pour prévenir les boucles infinies de relance.

## Déclencheur

`dax_loop_max_attempts_limiter` — avant tout envoi, pour vérifier que le nombre d'envois consécutifs sans réponse n'a pas dépassé la limite.

## Prérequis

- Historique des envois sans réponse

## GESTE (séquence atomique)

### GESTE-1 — Vérifier le nombre d'envois sans réponse

Compter le nombre d'envois consécutifs sans réponse. Si >= limite (défaut: 3), bloquer l'envoi.

## Règles d'or

- Limite par défaut: 3 envois sans réponse
- Au-delà, bloquer et alerter
- Pas de réessai automatique après la limite

## Preuve d'exécution

- Date/heure : 2026-11-30T06:41:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_MAX_ATTEMPTS_LIMITER_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-max-attempts-limiter/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-max-attempts-limiter/dax_loop_max_attempts_limiter.py` |
