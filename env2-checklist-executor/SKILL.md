---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_ENV2_CHECKLIST_EXECUTOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/env2-checklist-executor/SKILL.md
path: env2-checklist-executor
name: env2-checklist-executor
description: "Exécute CHECKLIST_ENV2_TEST.md de bout en bout sur ENV2 (matériel, logiciel, CDP, WAZAA, Rocket) et injecte les résultats dans DAX_REGISTRE.yaml (section resultats_checklist_env2_execution)."
trigger: env2_checklist_executor
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: env2-checklist-executor-001
timestamp: "2026-11-30T05:22:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-ENV2-CHECKLIST-EXECUTOR-001"
---

# env2-checklist-executor

## Objectif

Exécuter la check-list de test ENV2 (`CHECKLIST_ENV2_TEST.md`) sur la station HP Z600, de bout en bout, et injecter les résultats dans `DAX_REGISTRE.yaml` sous la section `resultats_checklist_env2_execution` avec `statut_global`.

Couvre :
- Tests 3.x (base : CDP local, capture DOM, répétabilité, websocket)
- Tests 4.x (spécifiques ENV2 : pas d'AVX2, pas de WSL2, performance capture, mémoire)
- Tests 5.x (intégration WAZAA : accessible, topics, daemon)
- Vérification Rocket (présence/absence sur disque)
- Critères de validation globaux et signature de validation

## Déclencheur

- `env2_checklist_executor` — exécution complète de la check-list ENV2
- Validation matérielle récurrente avant tout nouveau commit DAX
- Détection de dégradation matérielle ou logicielle sur ENV2

## Prérequis

- Station ENV2 (HP Z600, double Xeon E5620, 24 Go DDR3 ECC, SSE4.2 sans AVX2)
- Python 3.x + module `websocket` + `yaml`
- Port CDP 9222 exposé (Chromium Profil 2)
- `CHECKLIST_ENV2_TEST.md` présent dans `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER/`
- `DAX_REGISTRE.yaml` en écriture

## GESTES (séquence atomique)

### GESTE-1 — Pré-requis matériels (section 1)

Vérifier CPU, cœurs logiques, RAM, instruction set (SSE4.2 présent, AVX2 absent), Hyper-Threading, WSL2 absent, disques C:/D:, synCDP exclu.

### GESTE-2 — Pré-requis logiciels (section 2)

Vérifier Python, pip, websocket-client, Git, Chromium Profil 2, port 9222 accessible, repos gerivdb clonés.

### GESTE-3 — Tests de base (section 3)

Exécuter Test 3.1 (CDP local), 3.2 (capture DOM), 3.3 (répétabilité 5 essais), 3.4 (websocket). Écrire les fichiers de preuve dans `dax_captures/`.

### GESTE-4 — Tests spécifiques ENV2 (section 4)

Exécuter Test 4.1 (pas d'AVX2), 4.2 (WSL2), 4.3 (performance capture < 30s), 4.4 (mémoire).

### GESTE-5 — Intégration WAZAA (section 5)

Vérifier REPO.yaml, compter les topics (> 50), tester le daemon sur port 8200 (conditionnel).

### GESTE-6 — Vérification Rocket

Vérifier les chemins `D:\DO\WEB\TOOLS\L4-TOOLS\ROCKET` et `D:\DO\WEB\TOOLS\ROCKET`.

### GESTE-7 — Injection dans DAX_REGISTRE.yaml

Mettre à jour `etape_6` (statut FAIT) et ajouter/remplacer la section `resultats_checklist_env2_execution` avec tous les résultats, `statut_global`, et `verification_rocket`.

## Règles d'or

- Tous les tests 3.x doivent passer (CDP fonctionnel)
- Tous les tests 4.x doivent passer (contraintes matérielles respectées)
- Tous les tests 5.x doivent passer (WAZAA accessible, 5.3 conditionnel)
- Aucun échec sur les tests de répétabilité
- Hash SHA-256 des captures cohérents entre essais
- Preuves écrites sur disque dans `dax_captures/`

## Preuve d'exécution

- Date/heure : 2026-11-30T05:08:27Z (exécution ENV2 validée)
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_ENV2_CHECKLIST_EXECUTOR_20261130
- Résultat : `statut_global: PASS`

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Check-list | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\CHECKLIST_ENV2_TEST.md` |
| Script capture | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_capture_cdp.py` |
| Script répétabilité | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_repeatability_test.py` |
| Registre | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml` |
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\env2-checklist-executor/SKILL.md` |
