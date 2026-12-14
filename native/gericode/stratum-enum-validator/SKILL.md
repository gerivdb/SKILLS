---
name: stratum-enum-validator
description: >
  Validation autonome de l'enum des strates canoniques (P1). Charge
  strata-enum.json et rejette toute valeur de stratum/strate hors enum
  (L0-CANON, L1-INFRA, L2-PLATFORM, L3-CITIZENS, L4-TOOLS, L5-ARCHIVE, L6-WORK).
version: "1.0.0"
status: active
intent_hash: 0xSTRATUM_ENUM_VALIDATOR_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/stratum-enum-validator/SKILL.md
triggers:
  - "valider enum strates"
  - "stratum hors enum"
  - "verifier strate canonique"
  - "stratum-enum-validator"
tools:
  - read
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - stratum-enum-validator

> **Verdict** : **SKILL D'EXECUTION** - Validation autonome de l'enum des strates canoniques.

---

## Objectif

Charger `strata-enum.json` (Primitive P1) et valider qu'une valeur de `strate` ou
`stratum` appartient à l'enum canonique des 7 strates. Rejette toute valeur hors
enum (ex: `L0`, `L4`, `L1_CAUSALITY`, `L4-DEVTOOLS`).

Utilisé par S1 (strate-stratum-version-corrector), S4 (repo-identity-guard), et
strate-guard.py pour la validation de conformité des fichiers d'identité.

---

## Declencheur

- Validation manuelle d'une valeur de stratum/strate
- Validation de toutes les entrées de stratum-index.json (`--all-index`)
- Validation d'un fichier YAML d'identité (`--file`)
- Appel programmatique depuis d'autres skills (S1, S4)

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `valeur` | str | Valeur de stratum/strate à valider |
| `--file <chemin>` | Path | Valider strate/stratum d'un fichier YAML |
| `--all-index` | flag | Valider toutes les entrées de stratum-index.json |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| Code de sortie | int | 0 = valide, 1 = invalide/hors enum, 2 = erreur fatale |
| Message stdout | str | Résultat de la validation |

---

## Regles

1. L'enum canonique provient de `strata-enum.json` (P1) uniquement.
2. Alias reconnus (normalisation additive) : L0→L0-CANON, L4→L4-TOOLS, L1_CAUSALITY→L1-INFRA, L4-DEVTOOLS→L4-TOOLS.
3. Toute valeur non normalisable vers l'enum est rejetée (exit 1).
4. Lecture seule : aucune modification de fichier.

---

## Exemple d'usage

```bash
python stratum_enum_validator.py L4-TOOLS
# OK - 'L4-TOOLS' valide contre l'enum des strates

python stratum_enum_validator.py L4
# NON CONFORME - 'L4' hors enum

python stratum_enum_validator.py --all-index
# Valide toutes les 189 entree de stratum-index.json

python stratum_enum_validator.py --file mon-depot/REPO.yaml
# Valide strate et stratum du fichier d'identite
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_valeur_dans_enum` | L4-TOOLS valide | exit 0 |
| `test_valeur_hors_enum` | L999 invalide | exit 1 |
| `test_alias_normalise` | L4 -> L4-TOOLS | exit 0 |
| `test_index_toutes_entrees` | --all-index sur 189 entree | 0 rejet |
| `test_fichier_yaml_conforme` | REPO.yaml valide | exit 0 |
| `test_fichier_yaml_hors_enum` | stratum hors enum | exit 1 |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3011   strate/stratum dans l'enum P1 (7 valeurs)                           |
| P-3012   alias L0, L4, L1_CAUSALITY, L4-DEVTOOLS normalises                  |
| P-3013   valeur hors enum rejetee (exit 1)                                   |
| P-3014   --all-index : 0 rejet sur 189 entree                                |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3011, P-3012, P-3013, P-3014 passent |
| [OK] | `--all-index` retourne exit 0 (0 rejet sur stratum-index.json) |
| [OK] | SKILL.md conforme (frontmatter YAML, triggers, critères, probes) |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json`
- `C:\Users\GG\.kilocode\rules\explicit-path-compliance.md`
