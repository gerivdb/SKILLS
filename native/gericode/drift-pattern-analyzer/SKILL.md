---
name: drift-pattern-analyzer
description: >
  Analyse les rapports d'index-drift-detector et les alertes stratum-guard pour
  détecter les dérives d'identité récurrentes. Enregistre les patterns dans
  drift-patterns-registry.yaml avec un compteur de répétitions, afin d'alimenter
  prevention-rule-generator (boucle d'auto-apprentissage des règles de prévention).
version: "1.0.0"
status: active
intent_hash: 0xDRIFT_PATTERN_ANALYZER_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/drift-pattern-analyzer/SKILL.md
triggers:
  - "analyse patterns derive"
  - "drift-pattern-analyzer"
  - "extraction pattern derive identite"
tools:
  - read
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - drift-pattern-analyzer

> **Verdict** : **SKILL D'EXECUTION** - Analyseur de patterns de dérive d'identité.

---

## Objectif

Lire les rapports d'index-drift-detector et les fichiers d'alerte pour détecter les
dérives d'identité récurrentes (status en majuscules, alias de strate, repo en dict,
désalignement strate/stratum, clés racine manquantes, entrées orphelines).
Chaque pattern détecté est enregistré dans `drift-patterns-registry.yaml` avec un
compteur de répétitions, permettant de générer des règles de prévention ciblées.

---

## Declencheur

- Rapport d'index-drift-detector disponible (`--rapport`)
- Scan du répertoire d'alertes (`--scan-alertes`)
- Invocation par drift-analyzer-citizen (périodique)

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `--rapport <chemin>` | Path | Rapport JSON d'index-drift-detector |
| `--registry <chemin>` | Path | drift-patterns-registry.yaml (défaut C0) |
| `--scan-alertes <repertoire>` | Path | Répertoire des fichiers d'alerte à scanner |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `drift-patterns-registry.yaml` | file | Registre des patterns de dérive avec compteurs |
| Code de sortie | int | 0 = analyse terminée |

---

## Regles

1. Patterns connus : status majuscules, alias de strate, repo en dict, désalignement strate/stratum, clés racine manquantes, entrées orphelines.
2. Idempotent : un pattern déjà présent voit son `repeat_count` incrémenté, pas dupliqué.
3. Chaque pattern reçoit une `prevention_rule` associée.
4. Lecture seule sur les rapports ; écriture uniquement sur le registre.

---

## Exemple d'usage

```bash
python drift_pattern_analyzer.py --rapport drift-rapport.json
# 1 nouveau(x) pattern(s), 1 enregistrement(s) nouveau(x)

python drift_pattern_analyzer.py --scan-alertes D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\logs
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_analyse_status_majuscules` | Détecte P-STATUS-UPPERCASE | pattern présent |
| `test_analyse_stratum_alias` | Détecte P-STRATUM-ALIAS | pattern présent |
| `test_analyse_repo_dict` | Détecte P-REPO-DICT | pattern présent |
| `test_analyse_missing_keys` | Détecte P-MISSING-ROOT-KEYS | pattern présent |
| `test_idempotence` | Même pattern 2 fois → repeat_count=2 | pas de doublon |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3030   Patterns de dérive détectés dans les rapports                       |
| P-3031   Registre mis à jour avec compteurs de répétitions                   |
| P-3032   Pas de doublon de pattern (idempotent)                              |
| P-3033   Chaque pattern a une prevention_rule associée                       |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3030, P-3031, P-3032, P-3033 passent |
| [OK] | Registre contient les 6 patterns connus après scan complet |
| [OK] | `--scan-alertes` extrait les patterns des fichiers .alert |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\drift-patterns-registry.yaml`
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\native\gericode\prevention-rule-generator\`
