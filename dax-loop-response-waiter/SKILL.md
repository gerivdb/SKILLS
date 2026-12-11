---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_RESPONSE_WAITER_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-response-waiter/SKILL.md
path: dax-loop-response-waiter
name: dax-loop-response-waiter
description: "Attend une réponse avant tout nouvel envoi, avec timeout borné, pour éviter l'envoi répétitif sans réponse dans une boucle d'ingénierie."
trigger: dax_loop_response_waiter
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-response-waiter-001
timestamp: "2026-11-30T06:40:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-RESPONSE-WAITER-001"
---

# dax-loop-response-waiter

## Objectif

Attendre une réponse avant tout nouvel envoi, avec timeout borné, pour éviter l'envoi répétitif sans réponse dans une boucle d'ingénierie.

## Déclencheur

`dax_loop_response_waiter` — après tout envoi de message, avant tout renvoi.

## Prérequis

- Port CDP 9222 exposé sur ENV2
- Module Python `websocket`

## GESTE (séquence atomique)

### GESTE-1 — Attendre avec timeout borné

Après tout envoi, attendre une réponse dans le DOM avec un timeout maximal de 30 secondes, vérification toutes les 2 secondes.

### GESTE-2 — Décision

- Réponse reçue avant timeout → poursuivre (nouvel envoi autorisé)
- Timeout atteint → bloquer tout nouvel envoi, alerter

## Règles d'or

- Jamais envoyer un nouveau message sans avoir attendu une réponse (ou un timeout documenté)
- Timeout maximal : 30 secondes
- Le timeout doit être journalisé avec horodatage UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:40:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_RESPONSE_Waiter_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-response-waiter/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-response-waiter/dax_loop_response_waiter.py` |
