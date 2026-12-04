---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-03"
intent_hash: 0xSKILL_REPO_TOPOLOGY_VERIFIER_20261203
layer: L4-TOOLS
stratum: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: L4-TOOLS/SKILLS/skill-repo-topology-verifier/SKILL.md
path: skill-repo-topology-verifier
name: skill-repo-topology-verifier
description: "Vérifie qu'aucun lien, mapping, table ou base de données existant n'est cassé après registration d'un gros dossier dans DAX."
trigger: repo_topology_verify
anti_triggers: []
gericode_version: "1.0"
shard_id: G
turn_counter: 1
uuid: skill-repo-topology-verifier-001
timestamp: "2026-12-03T00:00:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-REPO-TOPOLOGY-VERIFIER-001"
---

# skill-repo-topology-verifier — Vérificateur de topologie post-registration

## Objectif

Vérifier qu'aucun lien, mapping, table ou base de données existant n'est cassé par une opération de registration ou de structuration de gros dossier dans DAX. Garantit la cohérence cross-repo (P-05 : Topologie préservée).

## Déclencheur

`repo_topology_verify` — demande de vérification topologique avant et après registration.

## Prérequis

- DAX `skills_database.db` accessible en lecture.
- `known_repositories.yaml` accessible.
- `unified-design` accessible.

## GESTE (séquence atomique)

### GESTE-1 — Vérifications avant écriture (V-01 à V-07)

Exécuter toutes les vérifications du citizen-topology-mapper avant toute modification DAX.

### GESTE-2 — Vérifications après écriture (V-02 à V-04)

Réexécuter les vérifications critiques DAX après écriture pour confirmer la cohérence.

### GESTE-3 — Rapport de vérification

Produire un rapport JSON avec : `vérifications_passées`, `vérifications_échouées`, `détails_échecs`, `utc`, `exit_code`.

## Règles d'or

- **P-05** : Aucun lien/mapping/table existant n'est cassé.
- **R-1** : Avant toute écriture DAX, exécuter V-01 à V-07.
- **R-2** : Si une vérification échoue, arrêter l'opération (exit 1).
- **R-3** : Après écriture DAX, réexécuter V-02 à V-04.
- **Logging** : `logging.getLogger(__name__)`, pas de `print()`.
- **IntentHash** : présent en frontmatter (0xSKILL_REPO_TOPOLOGY_VERIFIER_20261203).

## Preuve d'exécution

Rapport JSON de sortie avec `exit_code`, `utc`, et le détail des vérifications.

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill-repo-topology-verifier/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill-repo-topology-verifier/verify_topology.py` |
