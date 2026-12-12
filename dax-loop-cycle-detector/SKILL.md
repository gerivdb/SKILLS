---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOP_CYCLE_DETECTOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loop-cycle-detector/SKILL.md
path: dax-loop-cycle-detector
name: dax-loop-cycle-detector
description: "Détecte spécifiquement les cycles infinis de boucle d'ingénierie : même message envoyé plusieurs fois sans réponse différente entre deux, ou même hash DOM répété sur plusieurs tours consécutifs."
trigger: dax_loop_cycle_detector
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loop-cycle-detector-001
timestamp: "2026-11-30T06:32:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOP-CYCLE-DETECTOR-001"
---

# dax-loop-cycle-detector

## Objectif

Détecter spécifiquement les cycles infinis de boucle d'ingénierie :
1. Même message envoyé plusieurs fois sans réponse différente entre deux
2. Même hash DOM répété sur plusieurs tours consécutifs (stagnation)
3. Même intent_hash répété sans progression

## Déclencheur

`dax_loop_cycle_detector` — détection de cycle infini avant tout nouvel envoi, ou en audit sur historique de captures.

## Prérequis

- Fichiers de preuve dans `dax_captures/` (*.preuve.json)
- Historique des messages envoyés

## GESTES (séquence atomique)

### GESTE-1 — Détecter même message répété

Scanner les fichiers de preuve d'envoi pour trouver le même message (même texte ou même hash) envoyé N fois consécutifs sans réponse différente entre deux.

### GESTE-2 — Détecter même hash DOM répété

Comparer les hashs SHA-256 des captures DOM consécutives : si le même hash apparaît N fois, c'est une stagnation (cycle infini).

### GESTE-3 — Détecter même intent_hash répété

Vérifier qu'un même IntentHash n'apparaît pas N fois dans les preuves sans progression entre deux.

### GESTE-4 — Rapport de cycle

Produire un rapport listant chaque cycle détecté avec : tour, message répété, hash répété, nombre de répétitions, timestamp UTC.

## Règles d'or

- Un cycle infini est une erreur critique, pas une réessai
- Détection avant tout nouvel envoi pour bloquer l'envoi répétitif
- Le rapport doit être horodaté en UTC

## Preuve d'exécution

- Date/heure : 2026-11-30T06:32:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOP_CYCLE_DETECTOR_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cycle-detector/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loop-cycle-detector/dax_loop_cycle_detector.py` |
