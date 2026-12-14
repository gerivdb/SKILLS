---
name: prevention-rule-tester
description: >
  Teste une règle de prévention dans une sandbox avant activation. Une règle
  candidate est rejetée (status: rejected) si elle produit un faux positif sur
  l'échantillon de fichiers d'identité connus conformes. Sinon elle passe en
  status: active et peut être consommée par pre-mutation-identity-gate.
version: "1.0.0"
status: active
intent_hash: 0xPREVENTION_RULE_TESTER_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/prevention-rule-tester/SKILL.md
triggers:
  - "tester regle prevention"
  - "prevention-rule-tester"
  - "sandbox regle candidate"
tools:
  - read
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - prevention-rule-tester

> **Verdict** : **SKILL D'EXECUTION** - Testeur de règles de prévention (sandbox).

---

## Objectif

Avant activation d'une règle candidate (`prevention-rules.json`), ce skill la teste
sur un échantillon de fichiers d'identité connus conformes. Si un fichier conforme
est rejeté par la règle, celle-ci est marquée `rejected` (faux positif).
Sinon, elle passe en `active` et peut être consommée par `pre-mutation-identity-gate`.

---

## Declencheur

- Nouvelle règle candidate générée par prevention-rule-generator
- Invocation par drift-analyzer-citizen (périodique, `--tester-toutes`)
- Test manuel d'une règle spécifique (`--regle <id>`)

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `--regle <id>` | str | ID d'une règle candidate à tester |
| `--regles <chemin>` | Path | prevention-rules.json (défaut C0) |
| `--tester-toutes` | flag | Tester toutes les règles candidates |
| `--echantillon <repertoire>` | Path | Répertoire d'échantillons conformes |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `prevention-rules.json` | file | Règles avec status mis à jour (active/rejected) |
| Code de sortie | int | 0 = test terminé |

---

## Regles

1. Une règle candidate est testée sur l'échantillon de fichiers conformes.
2. Si un fichier conforme est rejeté → `status: rejected` (faux positif).
3. Sinon → `status: active` avec `activated_at_utc`.
4. Une règle déjà active ou rejetée n'est pas re-testée.

---

## Exemple d'usage

```bash
python prevention_rule_tester.py --regle P-STATUS-UPPERCASE
# Règle P-STATUS-UPPERCASE -> active

python prevention_rule_tester.py --tester-toutes
# P-STATUS-UPPERCASE -> active
# P-REPO-DICT -> rejected
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_tester_regle_valide` | Règle ne produisant pas de faux positif | active |
| `test_tester_regle_faux_positif` | Règle rejetant un conforme | rejected |
| `test_tester_toutes` | Toutes candidates testées | status mis à jour |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3050   Règle candidate testée avant activation                             |
| P-3051   Faux positif → status rejected                                      |
| P-3052   Pas de faux positif → status active                                 |
| P-3053   --tester-toutes traite toutes les candidates                        |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3050, P-3051, P-3052, P-3053 passent |
| [OK] | Aucune règle active sans avoir passé le test sandbox |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\prevention-rule-generator\`
