---
type: SKILL
version: "1.0.0"
status: active
date: "20261203"
intent_hash: 0xSKILL_PIPELINE_CONTINUITY_ENGINE_20261203
citizen: L1-INFRA
layer: L4
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\pipeline-continuity-engine\SKILL.md
---

# Skill — pipeline-continuity-engine

Orchestre le pipeline de continuité E2E (SOTA / Aufhebung) avec le Pending Queue Manager,
l'auto-guérison, le hash SHA-256 par étage, et l'injection Syngrep (Q243 + piano-diff + .sc).

## Objectifs

- Exécuter le pipeline 9 étages (pre-flight git, HOTL, GERICODE, tests, lint, format, dry-run causal, commit/push atomique, sync remote)
- Gérer la file persistante de jobs (retry exponentiel, circuit-breaker, dépendances DAG)
- Produire un rapport final avec taux de succès >= 85%
- Injecter les résultats dans Syngrep (.sx/.sg/.sc) avec scellement SHA-256

## Déclencheurs

- "pipeline continuité", "continuité E2E", "dev_continuity_loop", "pending queue manager"
- "SOTA continuity", "Aufhebung pipeline", "exécution pipeline E2E"

## Entrées

| Paramètre | Type | Description | Défaut |
|-----------|------|-------------|--------|
| repo_root | string | Racine du repo cible | répertoire courant |
| stop_on_failure | boolean | Arrêter au premier étage échoué | true |
| dry_run | boolean | Simulation sans exécution | false |
| syngrep_vault | string | Dossier vault Syngrep | C:\Users\GG\syngrep\vault |

## Sorties

| Champ | Type | Description |
|-------|------|-------------|
| run_id | string | Identifiant unique du run |
| overall_status | string | ok / failed / partial |
| success_rate | float | Taux de réussite en % |
| stages | array | Détails par étage (statut, durée, hash SHA-256) |
| syngrep_injected | boolean | Si le rapport a été injecté dans Syngrep |
| timestamp_utc | string | Horodatage de fin |

## GESTES (séquence atomique)

### GESTE-1 — Lancer le pipeline de continuité

```
python scripts/dev_continuity_loop.py
```

→ Sortie : rapport JSON dans `queue/continuity_report.json`

### GESTE-2 — Ajouter des jobs à la file d'attente

```
python scripts/pending_queue_manager.py add <paths> --max-retries 3 --stage <nom>
```

### GESTE-3 — Vérifier l'état de la file

```
python scripts/pending_queue_manager.py status
```

### GESTE-4 — Générer un rapport agrégé

```
python scripts/pending_queue_manager.py report
```

## Preuve d'exécution

- Horodatage UTC de chaque étage
- Hash SHA-256 de la sortie de chaque étage
- Rapport final JSON dans `queue/continuity_report.json`
- Événements tracés dans `queue/continuity_events.jsonl`

## Règles d'or

- Respecter `explicit-path-compliance` : chemins absolus uniquement
- Mode BDCP inviolable : aucun appel réseau direct
- Un fichier par commit (règle `hotl-execution-guardrails`)
- Taux de succès cible >= 85%
- Max 3 fichiers par commit (règle `git-atomic-commit`)

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill definition | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\pipeline-continuity-engine\SKILL.md` |
| Implémentation | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\pipeline-continuity-engine\impl\pipeline_continuity_engine.py` |
| Dev Continuity Loop | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\scripts\dev_continuity_loop.py` |
| Pending Queue Manager | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\scripts\pending_queue_manager.py` |
| PRD-MOC | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\PRD-MOC\PRD-MOC-CONTINUITY-PIPELINE-20261203.md` |
| ADR Backing | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\ADR\ADR-0045-dev-continuity-pipeline.md` |

## Hash de ce skill

Horodatage: 2026-12-03T06:00:00Z | WAL: 0x243 | IntentHash: 0xSKILL_PIPELINE_CONTINUITY_ENGINE_20261203
