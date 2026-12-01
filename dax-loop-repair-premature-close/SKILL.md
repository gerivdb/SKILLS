---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_REPAIR_PREMATURE_CLOSE_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-repair-premature-close/SKILL.md
path: dax-loop-repair-premature-close
name: dax-loop-repair-premature-close
description: "Annule ou corrige toute déclaration de succès ou 'boucle fermée' sans preuve de lecture DOM associée, en la remplaçant par une déclaration conditionnelle en attente de lecture."
trigger: dax_loop_repair_premature_close
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-repair-premature-close-001
timestamp: "2026-11-30T06:35:30Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-REPAIR-PREMATURE-CLOSE-001"
---

# dax-loop-repair-premature-close

## Objectif

Annuler ou corriger toute déclaration de succès ou "boucle fermée" sans preuve de lecture DOM associée (hash SHA-256 + UTC manquants).

## Déclencheur

`dax_loop_repair_premature_close` — après détection d'une déclaration de succès prématurée par `dax-loop-premature-close-detector`.

## Prérequis

- Journaux d'exécution des tours
- Fichiers de preuve dans `dax_captures/`

## GESTES (séquence atomique)

### GESTE-1 — Détecter déclaration prématurée

Scanner les journaux pour trouver toute mention de "succès", "boucle fermée", "terminé" sans fichier `*.preuve.json` de lecture associé au même tour.

### GESTE-2 — Annuler ou corriger

Remplacer la déclaration de succès par une déclaration conditionnelle en attente de lecture, jusqu'à ce que la preuve de lecture DOM soit produite.

### GESTE-3 — Bloquer la clôture

Bloquer toute nouvelle action tant qu'aucune preuve de lecture n'est produite pour le tour concerné.

## Règles d'or

- Une déclaration de succès sans preuve de lecture est une fausse clôture
- La correction doit être journalisée avec horodatage UTC
- Toute nouvelle action est bloquée tant que la preuve de lecture n'est pas produite

## Preuve d'exécution

- Date/heure : 2026-11-30T06:35:30Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_REPAIR_PREMATURE_CLOSE_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-premature-close/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-repair-premature-close/dax_loop_repair_premature_close.py` |
