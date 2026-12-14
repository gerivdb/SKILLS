---
name: auto-doc-generator
description: >
  Auto-documentation vivante : quand strata-enum.json (P1) évolue, régénère
  partiellement le schéma P2 (repo-identity.schema.json) pour qu'il reste
  cohérent avec l'enum, et vérifie la cohérence citoyen.yaml / vex.yaml avec
  l'enum des strates.
version: "1.0.0"
status: active
intent_hash: 0xAUTO_DOC_GENERATOR_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/auto-doc-generator/SKILL.md
triggers:
  - "evolution strata-enum"
  - "auto-doc-generator"
  - "verification coherence enum"
tools:
  - read
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - auto-doc-generator

> **Verdict** : **SKILL D'EXECUTION** - Auto-documentation vivante depuis strata-enum.json.

---

## Objectif

Quand `strata-enum.json` (P1) évolue, ce skill régénère partiellement :
- le schéma P2 (`repo-identity.schema.json`) avec l'enum des strates à jour,
- vérifie la cohérence de `citizen.yaml` et `vex.yaml` avec l'enum (`--verifier-coherence`).

Cela garantit que l'ajout d'une nouvelle strate se propage automatiquement au schéma et aux citoyens, sans dérive silencieuse.

---

## Declencheur

- Modification de `strata-enum.json`
- Vérification de cohérence (`--verifier-coherence`)

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `--enum <chemin>` | Path | strata-enum.json (défaut C0) |
| `--schema <chemin>` | Path | repo-identity.schema.json (sortie, défaut C0) |
| `--verifier-coherence` | flag | Vérifier la cohérence sans modifier |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `repo-identity.schema.json` | file | Schéma P2 régénéré avec l'enum à jour |
| Code de sortie | int | 0 = généré / vérifié |

---

## Regles

1. Le schéma P2 reflète exactement l'enum de strata-enum.json pour `strate` et `stratum`.
2. `--verifier-coherence` signale tout citoyen dont le stratum est hors enum.
3. Lecture seule sur strata-enum.json ; écriture sur le schéma P2.

---

## Exemple d'usage

```bash
python auto_doc_generator.py
# Schéma P2 régénéré avec 7 strates

python auto_doc_generator.py --verifier-coherence
# Cohérence OK — enum, schéma, citoyens et vex alignés
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_generation_schema` | Génère le schéma avec l'enum | enum dans schema |
| `test_verifier_coherence_ok` | Aucun citizen hors enum | exit 0 |
| `test_verifier_coherence_ko` | Citizen stratum hors enum | exit 1 |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3060   Schéma P2 enum == strata-enum.json enum                             |
| P-3061   Aucun citizen stratum hors enum                                     |
| P-3062   --verifier-coherence détecte les incohérences                       |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3060, P-3061, P-3062 passent |
| [OK] | `--verifier-coherence` retourne exit 0 quand tout est aligné |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\strata-enum.json`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\repo-identity.schema.json`
