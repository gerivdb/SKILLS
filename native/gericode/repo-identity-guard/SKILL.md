---
name: repo-identity-guard-skill
description: >
  Garde-fou préventif. Avant toute mutation sur un dépôt, vérifie que son fichier
  d'identité est conforme (strate, stratum, version, status, repo string).
  Appelé en pre-commit / pre-push via .githooks/.
version: "1.0.0"
status: active
intent_hash: 0xREPO_IDENTITY_GUARD_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/repo-identity-guard/SKILL.md
triggers:
  - "verifier identite"
  - "garde identite depot"
  - "repo-identity-guard"
  - "pre-commit identite"
tools:
  - read
  - write
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - repo-identity-guard-skill

> **Verdict** : **SKILL D'EXECUTION** - Garde-fou préventif sur les fichiers d'identité de dépôt.

---

## Objectif

Avant toute mutation sur un dépôt, vérifier que son fichier d'identité (`.repo-identity.yaml` ou `REPO.yaml`)
est conforme aux invariants : `strate`, `stratum`, `version`, `status`, `repo` (string), `name`, `type`.

Utilise l'enum des strates canoniques (P1) et le schéma JSON Schema (P2) pour la validation.

---

## Declencheur

- Pré-commit / pré-push sur un dépôt (via `.githooks/`)
- Vérification manuelle de l'identité d'un dépôt avant mutation
- Audit de conformité d'un fichier d'identité

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `check <local_path>` | str | Chemin local du dépôt à vérifier |
| `validate <fichier>` | str | Chemin vers un fichier d'identité à valider |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| Code de sortie | int | 0 = conforme, 1 = non conforme, 2 = erreur fatale |
| Message stdout | str | Résultat de la validation |

---

## Regles

1. `strate` et `stratum` doivent appartenir à l'enum `strata-enum.json` (P1).
2. `version` doit être au format semver (X.Y.Z).
3. `status` doit être `active`, `dormant` ou `archived`.
4. `repo` doit être une string, jamais un dict.
5. `name` et `type` doivent être des strings.
6. Validation JSON Schema optionnelle via `repo-identity.schema.json` (P2).
7. HOTL-compatible : lecture seule, aucune modification de fichier.

---

## Exemple d'usage

```bash
python repo_identity_guard.py check D:/DO/WEB/TOOLS/L4-TOOLS/SKILLS
# CONFORME : D:/DO/WEB/TOOLS/L4-TOOLS/SKILLS

python repo_identity_guard.py validate mon-fichier.yaml
# NON CONFORME : mon-fichier.yaml
#   - stratum hors enum ...
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_check_conforme` | Dépôt avec fichier d'identité valide | exit 0 |
| `test_check_non_conforme` | Dépôt avec stratum hors enum | exit 1 |
| `test_check_sans_fichier` | Dépôt sans fichier d'identité | exit 1 |
| `test_validate_conforme` | Fichier valide | exit 0 |
| `test_validate_repo_dict` | repo est un dict | exit 1 |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3007   strate et stratum dans l'enum P1                                    |
| P-3008   status in {active, dormant, archived}                               |
| P-3009   repo est une string (pas de dict)                                   |
| P-3010   version au format semver                                            |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3007, P-3008, P-3009, P-3010 passent |
| [OK] | `check` retourne exit 0 sur un dépôt conforme |
| [OK] | `validate` retourne exit 1 sur un fichier non conforme |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\repo-identity.schema.json`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\autopoietic-identity-contract.md`
- `.githooks/` (intégration pre-commit / pre-push)
