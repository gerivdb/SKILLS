---
name: prevention-rule-generator
description: >
  Génère les règles de prévention versionnées (prevention-rules.json) à partir
  du registre de dérives (drift-patterns-registry.yaml). Les règles sont créées
  avec status: candidate et doivent être testées par prevention-rule-tester
  avant d'être activées (status: active) et consommées par
  pre-mutation-identity-gate.
version: "1.0.0"
status: active
intent_hash: 0xPREVENTION_RULE_GENERATOR_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/prevention-rule-generator/SKILL.md
triggers:
  - "generer regles prevention"
  - "prevention-rule-generator"
  - "activation regle candidate"
tools:
  - read
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - prevention-rule-generator

> **Verdict** : **SKILL D'EXECUTION** - Générateur de règles de prévention versionnées.

---

## Objectif

Lire `drift-patterns-registry.yaml` et générer `prevention-rules.json` avec des
règles de prévention versionnées. Chaque règle reçoit un `status: candidate`
initial et doit être testée par `prevention-rule-tester` (sandbox) avant d'être
activée (`status: active`) et consommée par `pre-mutation-identity-gate`.

---

## Declencheur

- Nouveau pattern dans drift-patterns-registry.yaml
- Invocation par drift-analyzer-citizen (périodique)
- Activation manuelle d'une règle candidate (`--activer <id>`)

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `--registry <chemin>` | Path | drift-patterns-registry.yaml (défaut C0) |
| `--rules <chemin>` | Path | prevention-rules.json (défaut C0) |
| `--activer <id>` | str | Active une règle candidate |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `prevention-rules.json` | file | Règles de prévention versionnées |
| Code de sortie | int | 0 = génération terminée |

---

## Regles

1. Une règle par pattern unique (pas de doublon d'id).
2. Status initial : `candidate`.
3. Activation uniquement via `--activer` (après validation par le testeur).
4. Stats recomputées à chaque écriture (total, active, candidate, rejected, rolled-back).
5. Versioning de l'historique conservé.

---

## Exemple d'usage

```bash
python prevention_rule_generator.py
# 2 nouvelle(s) règle(s) générée(s)
# total=6 active=0 candidate=6

python prevention_rule_generator.py --activer P-STATUS-UPPERCASE
# Règle P-STATUS-UPPERCASE activée
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_generation_regles` | Génère des règles depuis le registre | règles créées |
| `test_activer_regle` | Passe candidate → active | status active |
| `test_pas_de_doublon` | Régénération ne duplique pas | id unique |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3040   Règles générées depuis le registre de dérives                       |
| P-3041   Status initial candidate                                            |
| P-3042   Pas de doublon d'id de règle                                        |
| P-3043   Stats recomputées à chaque écriture                                 |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3040, P-3041, P-3042, P-3043 passent |
| [OK] | `prevention-rules.json` valide JSON |
| [OK] | `--activer <id>` passe une règle en active |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\drift-patterns-registry.yaml`
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\prevention-rule-tester\`
