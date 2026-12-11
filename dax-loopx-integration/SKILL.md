---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_LOOPX_INTEGRATION_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-loopx-integration/SKILL.md
path: dax-loopx-integration
name: dax-loopx-integration
description: "Intègre le moteur de boucle LOOPX (L3-CITIZENS\LOOPX) comme moteur d'exécution des scripts de boucle DAX (rupture, réparation, prévention). Remplace l'exécution inline par LOOPX LoopExecutor, Registry, Convergence, Oscillation, Cadence et Safety."
trigger: dax_loopx_integration
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-loopx-integration-001
timestamp: "2026-11-30T06:57:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-LOOPX-INTEGRATION-001"
---

# dax-loopx-integration

## Objectif

Intégrer le moteur de boucle LOOPX (déployé dans L3-CITIZENS\LOOPX) comme moteur d'exécution des scripts de boucle DAX (rupture, réparation, prévention, surveillance). LOOPX fournit LoopExecutor, LoopRegistry, ConvergenceEngine, OscillationDetector, CadenceController et SafetyGovernor.

## Déclencheur

`dax_loopx_integration` — avant toute exécution de boucle DAX, pour utiliser LOOPX comme moteur au lieu de l'exécution inline.

## Prérequis

- LOOPX déployé dans D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX
- Module Python `loopx` accessible depuis le PYTHONPATH

## GESTE (séquence atomique)

### GESTE-1 — Initialiser LOOPX

Charger LoopExecutor, LoopRegistry, ConvergenceEngine, OscillationDetector, CadenceController, SafetyGovernor depuis LOOPX.core.

### GESTE-2 — Enregistrer la boucle dans le registre LOOPX

Enregistrer chaque boucle DAX (rupture, réparation, prévention) dans LoopRegistry avec sa définition.

### GESTE-3 — Exécuter via LOOPX

L'exécution de chaque boucle passe par LoopExecutor avec tick loop, détection de convergence, détection d'oscillation, contrôle de cadence et gouverneur de sécurité.

## Règles d'or

- Toute boucle DAX doit passer par LOOPX LoopExecutor
- Aucune exécution inline sans LOOPX
- Les oscillations et convergences sont détectées par LOOPX, pas par des vérifications ad hoc

## Preuve d'exécution

- Date/heure : 2026-11-30T06:57:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_LOOPX_INTEGRATION_20261130

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loopx-integration/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-loopx-integration/dax_loopx_integration.py` |
| Script opérationnel | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_loopx_integration.py` |
| LOOPX | `D:\DO\WEB\TOOLS\L3-CITIZENS\LOOPX` |
