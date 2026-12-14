---
name: pre-mutation-identity-gate
description: >
  Garde-fou pré-mutation sur les fichiers d'identité de dépôt. Valide contre
  P1 (strata-enum.json), P2 (repo-identity.schema.json) et C0
  (prevention-rules.json actives). Bloque toute écriture/édition non conforme
  avant qu'elle touche le disque. Invoqué par .githooks/pre-commit et pre-push.
version: "1.0.0"
status: active
intent_hash: 0xPRE_MUTATION_IDENTITY_GATE_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/pre-mutation-identity-gate/SKILL.md
triggers:
  - "garde fou pre-mutation"
  - "bloquer ecriture identite"
  - "pre-mutation-identity-gate"
  - "pre-commit identite"
tools:
  - read
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - pre-mutation-identity-gate

> **Verdict** : **SKILL D'EXECUTION** - Garde-fou pré-mutation sur les fichiers d'identité de dépôt.

---

## Objectif

Bloquer toute écriture/édition de fichier d'identité (`REPO.yaml` / `.repo-identity.yaml`)
non conforme avant qu'elle touche le disque. Valide contre :
- P1 : `strata-enum.json` (enum des strates canoniques)
- P2 : `repo-identity.schema.json` (schéma structurel)
- C0 : `prevention-rules.json` (règles de prévention actives, versionnées)

Utilisé par `.githooks/pre-commit` et `.githooks/pre-push` pour empêcher les
dérives d'identité à la source.

---

## Declencheur

- Pré-commit / pré-push sur un dépôt (via `.githooks/`)
- Validation manuelle d'un fichier d'identité avant écriture
- Tout outil qui invoque `pre_mutation_identity_gate.py gate <fichier>`

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `gate <fichier>` | Path | Chemin vers le fichier d'identité à valider |
| `--rules <chemin>` | Path | Chemin vers prevention-rules.json (défaut C0) |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| Code de sortie | int | 0 = autorisé, 1 = bloqué, 2 = erreur fatale |
| Message stdout | str | Résultat de la validation |

---

## Regles

1. `strate` et `stratum` doivent appartenir à l'enum P1 (après normalisation des alias).
2. `strate` et `stratum` doivent être alignés (égales après normalisation).
3. `version` doit être au format semver (X.Y.Z).
4. `status` doit être `active`, `dormant` ou `archived` (minuscules).
5. `repo` doit être une string, jamais un dict.
6. `name` et `type` doivent être des strings.
7. Les règles de prévention actives (C5) sont appliquées.
8. Validation JSON Schema optionnelle via P2.

---

## Exemple d'usage

```bash
python pre_mutation_identity_gate.py gate mon-depot/REPO.yaml
# AUTORISE : mon-depot/REPO.yaml

python pre_mutation_identity_gate.py gate mon-depot/REPO.yaml
# BLOQUE : mon-depot/REPO.yaml
#   - stratum 'L999' hors enum ...
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_gate_conforme` | Fichier d'identité valide | exit 0 |
| `test_gate_stratum_hors_enum` | stratum hors enum | exit 1 |
| `test_gate_repo_dict` | repo est un dict | exit 1 |
| `test_gate_status_majuscules` | status ACTIVE | exit 1 |
| `test_gate_strate_stratum_desaligne` | strate != stratum | exit 1 |
| `test_gate_sans_fichier` | Fichier introuvable | exit 2 |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3020   strate et stratum dans l'enum P1                                    |
| P-3021   strate et stratum alignes                                           |
| P-3022   status in {active, dormant, archived}                               |
| P-3023   repo est une string (pas de dict)                                   |
| P-3024   version au format semver                                            |
| P-3025   règles de prévention actives appliquees                             |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3020, P-3021, P-3022, P-3023, P-3024, P-3025 passent |
| [OK] | `gate` retourne exit 0 sur un fichier conforme |
| [OK] | `gate` retourne exit 1 sur un fichier non conforme |
| [OK] | `.githooks/pre-commit` invoque le gate sur les fichiers d'identité |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\repo-identity.schema.json`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json`
- `.githooks/pre-commit`, `.githooks/pre-push`
