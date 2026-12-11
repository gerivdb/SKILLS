---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_SILENT_FAILURE_DETECTOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-silent-failure-detector/SKILL.md
path: dax-loop-silent-failure-detector
name: dax-loop-silent-failure-detector
description: "Détecte les envois de message sans aucune réponse DOM (silence complet de l'interlocuteur) sur ENV2 via CDP port 9222."
trigger: dax_loop_silent_failure_detector
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-silent-failure-detector-001
timestamp: "2026-11-30T06:34:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-SILENT-FAILURE-DETECTOR-001"
---

# dax-loop-silent-failure-detector

## Objectif

Détecter les envois de message sans aucune réponse DOM (silence complet de l'interlocuteur) sur ENV2 via CDP port 9222.

## Déclencheur

`dax_loop_silent_failure_detector` — après tout envoi de message, pour vérifier qu'une réponse DOM est effectivement lue.

## Prérequis

- Chromium lancé avec CDP port 9222 sur ENV2
- Fichiers de preuve d'envoi dans `dax_captures/`

## GESTE (séquence atomique)

### GESTE-1 — Détecter envoi sans réponse

Scanner les fichiers de preuve d'envoi pour trouver ceux qui n'ont aucun fichier de lecture associé (même tour/timestamp).

### GESTE-2 — Alerter silence

Produire une alerte pour chaque envoi sans réponse : tour, timestamp, message envoyé, délai écoulé depuis l'envoi.

### GESTE-3 — Décider

- Réponse présente dans les X secondes → boucle continue
- Aucune réponse après timeout → silence détecté, alerter, ne pas déclarer succès

## Règles d'or

- Un envoi sans réponse n'est pas un succès
- Le silence doit être détecté et journalisé (UTC, délai)
- Toute déclaration de succès après silence est une fausse clôture

## Preuve d'exécution

- Date/heure : 2026-11-30T06:34:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_SILENT_FAILURE_DETECTOR_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-silent-failure-detector/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-silent-failure-detector/dax_loop_silent_failure_detector.py` |
