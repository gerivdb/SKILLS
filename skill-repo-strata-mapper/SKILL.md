---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-03"
intent_hash: 0xSKILL_REPO_STRATA_MAPPER_20261203
layer: L4-TOOLS
stratum: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: L4-TOOLS/SKILLS/skill-repo-strata-mapper/SKILL.md
path: skill-repo-strata-mapper
name: skill-repo-strata-mapper
description: "Assigne chaque entité d'un gros dossier à une strate canonique (L0-CANON à L6-WORK) selon unified-design. Résout l'incohérence stratum: '?'."
trigger: repo_strata_map
anti_triggers: []
gericode_version: "1.0"
shard_id: G
turn_counter: 1
uuid: skill-repo-strata-mapper-001
timestamp: "2026-12-03T00:00:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-REPO-STRATA-MAPPER-001"
---

# skill-repo-strata-mapper — Assignation de strates canoniques

## Objectif

Assigner chaque entité (dossier, fichier) d'un gros dossier à une strate canonique (L0-CANON à L6-WORK) selon le référentiel `unified-design`. Résout l'incohérence `stratum: '?'` observée pour `${DEVTOOLS_HUB}` dans `known_repositories.yaml`.

## Déclencheur

`repo_strata_map` — demande d'assignation de strates pour un gros dossier.

## Prérequis

- `citizen-strata-assigner` (L3) disponible.
- Référentiel `unified-design` accessible.
- Chemin cible fourni explicitement.

## GESTE (séquence atomique)

### GESTE-1 — Lecture du mapping de strates

Lire le mapping de strates depuis `unified-design` (principes P-03 : stratum obligatoire).

### GESTE-2 — Assignation par contenu dominant

Pour chaque dossier racine du cible, assigner la strate selon le contenu dominant (ex. `scripts` → L1-INFRA, `tools` → L4-TOOLS, `.archive` → Archives).

### GESTE-3 — Résolution de stratum: '?'

Pour l'entité racine (`devtools-root`), assigner `L0-CANON` (hub central opérationnel) tout en respectant `out_of_L_strates: true` (le dossier reste physiquement à `${DEVTOOLS_HUB}`).

### GESTE-4 — Rapport d'assignation

Produire un rapport JSON avec : `entity`, `stratum_assigné`, `source_mapping`, `utc`, `exit_code`.

## Règles d'or

- **P-03** : Toute entité doit avoir un `stratum` renseigné (pas de `'?'`).
- **R-2** : `${DEVTOOLS_HUB}` reste à `${DEVTOOLS_HUB}` (`must_not_relocate: true`).
- **Logging** : `logging.getLogger(__name__)`, pas de `print()`.
- **IntentHash** : présent en frontmatter (0xSKILL_REPO_STRATA_MAPPER_20261203).

## Preuve d'exécution

Rapport JSON de sortie avec `stratum_assigné`, `utc`, `exit_code`.

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `${ECOS_ROOT}/L4-TOOLS/SKILLS/skill-repo-strata-mapper/SKILL.md` |
| Script | `${ECOS_ROOT}/L4-TOOLS/SKILLS/skill-repo-strata-mapper/map_strata.py` |
