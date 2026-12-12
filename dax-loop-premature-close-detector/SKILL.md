---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_PREMATURE_CLOSE_DETECTOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-premature-close-detector/SKILL.md
path: dax-loop-premature-close-detector
name: dax-loop-premature-close-detector
description: "Détecte les déclarations de succès ou 'boucle fermée' sans preuve de lecture DOM associée (hash SHA-256 + UTC manquants)."
trigger: dax_loop_premature_close_detector
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-premature-close-detector-001
timestamp: "2026-11-30T06:33:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-PREMATURE-CLOSE-DETECTOR-001"
---

# dax-loop-premature-close-detector

## Objectif

Détecter les déclarations de succès ou "boucle fermée" sans preuve de lecture DOM associée (hash SHA-256 + UTC manquants).

## Déclencheur

`dax_loop_premature_close_detector` — avant toute déclaration de succès ou de clôture de tour.

## Prérequis

- Fichiers de preuve dans `dax_captures/`
- Journaux d'exécution des tours

## GESTES (séquence atomique)

### GESTE-1 — Détecter déclaration de succès sans preuve

Scanner les journaux et fichiers de preuve pour trouver toute mention de "succès", "boucle fermée", "terminé" sans fichier `*.preuve.json` de lecture associé au même tour.

### GESTE-2 — Alerter

Produire une alerte pour chaque déclaration prématurée trouvée avec : tour, timestamp, type de déclaration, preuve manquante.

### GESTE-3 — Bloquer

Bloquer toute nouvelle action tant qu'une déclaration prématurée n'est pas résolue (proof de lecture produite).

## Règles d'or

- Interdiction de déclarer succès sans preuve de lecture DOM
- Une déclaration prématurée bloque la clôture de la boucle (fail-closed)
- Le rapport doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:33:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_PREMATURE_CLOSE_DETECTOR_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-premature-close-detector/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-premature-close-detector/dax_loop_premature_close_detector.py` |
