---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPAIR_ALERT_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-repair-alert/SKILL.md
path: dax-loop-repair-alert
name: dax-loop-repair-alert
description: "Alerte quand une réparation de boucle est impossible (pas de réponse dans le DOM, timeout, erreur de lecture), pour ne pas laisser une rupture non traitée sans signalement."
trigger: dax_loop_repair_alert
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-repair-alert-001
timestamp: "2026-11-30T06:38:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPAIR-ALERT-001"
---

# dax-loop-repair-alert

## Objectif

Alerter quand une réparation de boucle est impossible (pas de réponse dans le DOM, timeout, erreur de lecture), pour ne pas laisser une rupture non traitée sans signalement.

## Déclencheur

`dax_loop_repair_alert` — après une tentative de réparation qui a échoué.

## Prérequis

- Fichier de preuve d'envoi sans lecture associée

## GESTE (séquence atomique)

### GESTE-1 — Détecter l'échec de réparation

Identifier qu'une réparation a échoué (pas de réponse dans le DOM après timeout, erreur de lecture, fichier corrompu).

### GESTE-2 — Produire l'alerte

Afficher une alerte avec : fichier source, timestamp, type d'échec, cause, recommandation (changer de message, attendre, intervention manuelle).

### GESTE-3 — Bloquer la clôture

Bloquer toute déclaration de succès ou "boucle fermée" pour le tour concerné tant que l'échec n'est pas résolu.

## Règles d'or

- Une réparation échouée doit être signalée, pas silencieusement ignorée
- L'alerte doit être horodatée en UTC
- Toute clôture est bloquée tant que l'échec n'est pas résolu

## Preuve d'exécution

- Date/heure : 2026-11-30T06:38:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPAIR_ALERT_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-alert/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-alert/dax_loop_repair_alert.py` |
