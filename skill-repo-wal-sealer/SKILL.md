---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-03"
intent_hash: 0xSKILL_REPO_WAL_SEALER_20261203
layer: L4-TOOLS
stratum: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: L4-TOOLS/SKILLS/skill-repo-wal-sealer/SKILL.md
path: skill-repo-wal-sealer
name: skill-repo-wal-sealer
description: "Scelle chaque tour de registration de gros dossier dans proofs et wal_entries (WAL 0x243) avec preuve d'exécution : exit_code, sha256, utc, target."
trigger: repo_wal_seal
anti_triggers: []
gericode_version: "1.0"
shard_id: G
turn_counter: 1
uuid: skill-repo-wal-sealer-001
timestamp: "2026-12-03T00:00:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-REPO-WAL-SEALER-001"
---

# skill-repo-wal-sealer — Scellement WAL 0x243 pour registration de gros dossier

## Objectif

Sceller chaque tour de registration ou de modification d'un gros dossier dans `proofs` et `wal_entries` (WAL 0x243) avec preuve d'exécution : `exit_code`, `sha256`, `utc` ISO-8601, `target`.

## Déclencheur

`repo_wal_seal` — demande de scellement WAL pour un tour de registration.

## Prérequis

- DAX `skills_database.db` accessible en lecture/écriture.
- `citizen-wal-sealer-devtools` (L3) disponible.
- Hash SHA-256 du manifeste disponible.

## GESTE (séquence atomique)

### GESTE-1 — Vérification d'idempotence

Vérifier que `repos.hash_sha256` n'est pas déjà non vide pour la cible (P-06 : idempotence de refus). Si déjà scellé, refuser (exit 1).

### GESTE-2 — Écriture dans proofs

Insérer une entrée dans `proofs` avec : `action`, `entity_name`, `hash_sha256`, `timestamp_utc`, `exit_code`, `details`.

### GESTE-3 — Écriture dans wal_entries

Insérer une entrée dans `wal_entries` (WAL 0x243 append-only) avec la chaîne de causalité.

### GESTE-4 — Mise à jour de repos

Compléter `repos.hash_sha256` et `repos.last_validated_utc` pour l'entité cible.

### GESTE-5 — Rapport de scellement

Produire un rapport JSON avec : `exit_code`, `sha256`, `utc`, `target`, `wal_seal`.

## Règles d'or

- **P-01** : Immutabilité des preuves (append-only).
- **P-06** : Idempotence de refus (déjà scellé → exit 1).
- **P-07** : Preuve fraîche (exit_code, sha256, utc).
- **Logging** : `logging.getLogger(__name__)`, pas de `print()`.
- **IntentHash** : présent en frontmatter (0xSKILL_REPO_WAL_SEALER_20261203).

## Preuve d'exécution

Rapport JSON de sortie avec `exit_code`, `sha256`, `utc`, `target`, `wal_seal: 0x243`.

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill-repo-wal-sealer/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill-repo-wal-sealer/seal_wal.py` |
