---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_RUPTURE_DETECTOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-rupture-detector/SKILL.md
path: dax-loop-rupture-detector
name: dax-loop-rupture-detector
description: "Détecte les ruptures de boucle d'ingénierie (envoi de message sans lecture de la réponse, déclaration de succès sans preuve de lecture DOM, cycle infinis de même message) sur ENV2 via CDP port 9222."
trigger: dax_loop_rupture_detector
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-rupture-detector-001
timestamp: "2026-11-30T06:30:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-RUPTURE-DETECTOR-001"
---

# dax-loop-rupture-detector

## Objectif

Détecter les ruptures de boucle d'ingénierie HOTL sur ENV2 :
1. Envoi de message sans lecture de la réponse de l'interlocuteur dans le DOM
2. Déclaration de succès ou "boucle fermée" sans preuve de lecture DOM (hash SHA-256 + UTC)
3. Cycle infini : même message envoyé plusieurs fois sans progression

## Déclencheur

`dax_loop_rupture_detector` — avant toute clôture de tour, pour vérifier qu'aucune rupture n'est présente.

## Prérequis

- Chromium lancé avec CDP port 9222 sur ENV2
- Fichiers de preuve dans `dax_captures/` (*.preuve.json)
- Scripts de capture précédents disponibles

## GESTES (séquence atomique)

### GESTE-1 — Détecter envoi sans lecture

Scanner `dax_captures/` pour trouver un fichier `.preuve.json` d'envoi sans fichier de lecture correspondant (même tour, hash de réponse manquant).

### GESTE-2 — Détecter déclaration prématurée

Rechercher dans les journaux toute mention de "succès", "boucle fermée", "terminé" sans fichier de preuve de lecture associé au même tour.

### GESTE-3 — Détecter cycle infini

Comparer les messages envoyés consécutifs : si le même message apparaît N fois sans réponse différente entre deux, c'est un cycle infini.

### GESTE-4 — Rapport

Produire un rapport listant chaque rupture avec : tour, timestamp UTC, type de rupture, preuve manquante, code de retour.

## Règles d'or

- Toute rupture détectée bloque la clôture de la boucle (fail-closed)
- Un cycle infini est une erreur critique, pas une réessai
- Le rapport doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:30:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_RUPTURE_DETECTOR_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-rupture-detector/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-rupture-detector/dax_loop_rupture_detector.py` |
