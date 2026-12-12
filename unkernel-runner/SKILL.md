---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-01"
intent_hash: 0xUNKERNEL_RUNNER_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/unkernel-runner/SKILL.md
path: unkernel-runner
name: unkernel-runner
description: "Runner Python léger pour invoquer le wrapper JS unkernel.wasm avec Node 24.7.0. Capture la sortie JSON, calcule le hash SHA-256 de la preuve, horodate en UTC à la seconde, retourne un code de retour machine (exit_code == 0 si succès). Sans dépendance réseau, sans AVX2, sans HT, sans WSL2."
trigger: unkernel_runner
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: unkernel-runner-001
timestamp: "2026-12-01T02:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-UNKERNEL-RUNNER-001"
---

# unkernel-runner

## Objectif

Runner Python léger invoquant le wrapper JS `unkernel_wrapper.js` pour charger et instancier le module WebAssembly `unkernel.wasm` via Node 24.7.0. Retourne une preuve d'exécution : code de retour machine, hash SHA-256, horodatage UTC à la seconde, et sortie standard.

## Déclencheur

`unkernel_runner` — exécution locale légère via unkernel.wasm pour tâches hors navigateur.

## Prérequis

- Node 24.7.0 installé et accessible dans le PATH
- Fichiers `unkernel_runner.py`, `js/unkernel_wrapper.js`, `js/unkernel.wasm` présents dans `chrome-ext-clawx/`
- Sans dépendance réseau, sans AVX2, sans Hyper-Threading, sans WSL2

## Format de preuve

```json
{
  "ok": true,
  "exit_code": 0,
  "sha256": "<hash de la preuve>",
  "utc": "2026-12-01T02:40:00Z",
  "wasm_path": "...",
  "result": "..."
}
```

## Utilisation

```
python unkernel_runner.py [wasm_path]
```

Sans argument, utilise `js/unkernel.wasm` par défaut.

## Contrat de non-pollution

- Pas de dépendance navigateur
- Pas de boucle lourde
- Compatible dual Xeon E5620 sans AVX2/HT/WSL2

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\unkernel-runner/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\unkernel_runner.py` |
| Wrapper JS | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\js\unkernel_wrapper.js` |
| Wasm | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\js\unkernel.wasm` |
