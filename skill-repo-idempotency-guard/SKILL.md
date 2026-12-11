---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-03"
intent_hash: 0xSKILL_REPO_IDEMPOTENCY_GUARD_20261203
layer: L4-TOOLS
stratum: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: L4-TOOLS/SKILLS/skill-repo-idempotency-guard/SKILL.md
path: skill-repo-idempotency-guard
name: skill-repo-idempotency-guard
description: "Refuse l'exécution d'un script de registration si hash_sha256 déjà présent dans repos (idempotence de refus, P-06)."
trigger: repo_idempotency_check
anti_triggers: []
gericode_version: "1.0"
shard_id: G
turn_counter: 1
uuid: skill-repo-idempotency-guard-001
timestamp: "2026-12-03T00:00:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-REPO-IDEMPOTENCY-GUARD-001"
---

# skill-repo-idempotency-guard — Garde d'idempotence de refus

## Objectif

Refuser l'exécution d'un script de registration si `hash_sha256` est déjà présent dans la table `repos` de DAX pour la cible donnée. Applique le principe P-06 : idempotence de refus (pas de réécriture silencieuse).

## Déclencheur

`repo_idempotency_check` — vérification d'idempotence avant exécution d'un script de registration.

## Prérequis

- DAX `skills_database.db` accessible en lecture.
- Nom de l'entité cible (ex. `gerivdb/DevTools`).

## GESTE (séquence atomique)

### GESTE-1 — Lecture de repos

Interroger la table `repos` pour l'entité cible.

### GESTE-2 — Vérification de hash_sha256

Si `hash_sha256` est non vide pour l'entité cible, refuser l'exécution (exit 1, message clair).

### GESTE-3 — Autorisation

Si `hash_sha256` est vide ou nul, autoriser l'exécution (exit 0).

## Règles d'or

- **P-06** : Si `hash_sha256` déjà présent → arrêt du script (exit 1).
- **Aucune réécriture** : jamais de `DELETE` puis réinsère silencieuse.
- **Logging** : `logging.getLogger(__name__)`, pas de `print()`.
- **IntentHash** : présent en frontmatter (0xSKILL_REPO_IDEMPOTENCY_GUARD_20261203).

## Preuve d'exécution

Sortie : `exit_code` (0 = autorisé, 1 = refusé), `utc`, `entité_cible`, `hash_sha256_présent` (booléen).

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill-repo-idempotency-guard/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\skill-repo-idempotency-guard/check_idempotency.py` |
