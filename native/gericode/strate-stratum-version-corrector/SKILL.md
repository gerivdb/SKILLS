---
name: strate-stratum-version-corrector
description: >
  Corrige l'ordre canonique strate -> stratum -> version dans tous les
  REPO.yaml et .repo-identity.yaml d'une strate L*. Ajoute les cles manquantes
  (stratum, version) et valide le YAML apres chaque correction (mode HOTL :
  ajout uniquement, pas de suppression sauf reordre de clefs).
version: "1.0.0"
status: active
intent_hash: 0xSTRATE_STRATUM_VERSION_CORRECTOR_20261212
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/strate-stratum-version-corrector/SKILL.md
triggers:
  - "corriger strate"
  - "stratum version"
  - "ordre canonique"
  - "normaliser REPO.yaml"
tools:
  - read
  - write
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - strate-stratum-version-corrector

> **Verdict** : **SKILL D'EXECUTION** - Correction de l'ordre canonique strate/stratum/version.

---

## Objectif

Lire `stratum-index.json`, identifier les entites non conformes (cles manquantes ou
ordre incorrect), et corriger chaque fichier cible :
1. Ajouter `strate` si absent.
2. Ajouter `stratum` si absent.
3. Ajouter `version` si absent.
4. Reordonner pour respecter `strate -> stratum -> version`.
5. Valider `yaml.safe_load` apres chaque edit.

Mode HOTL : actions additives uniquement. Aucune suppression de ligne existante
sauf reordre de clefs (deplacement de `version`).

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `index_path` | Path | Chemin du stratum-index.json |
| `strates` | list[str] | Strates a traiter (defaut: toutes) |
| `dry_run` | bool | Si True, ne modifie rien (rapport seulement) |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `correction-report.json` | file | Rapport des corrections effectuees |
| Fichiers REPO.yaml / .repo-identity.yaml | file | Fichiers corrigés |

---

## Ordre canonique

`strate` → `stratum` → `version`.

Exemple avant/après :

```yaml
# Avant (ordre incorrect)
strate: L4
profil: CITIZEN
version: "1.0.0"

# Après (ordre canonique)
strate: L4
stratum: L4-TOOLS
version: "1.0.0"
profil: CITIZEN
```

---

## Regles

1. Lire le bloc exact (fichier + lignes) avant chaque edit.
2. Un seul fichier édite a la fois.
3. Pas de modification a l'aveugle : si le bloc strate/stratum/version est
   introuvable, arreter et demander precision.
4. Validation YAML apres chaque edit : `python -c "import yaml; yaml.safe_load(...)"`.
5. Mode HOTL : ajout uniquement, pas de suppression sauf reordre de clefs.
6. Sauvegarder chaque fichier avant modification (rollback possible).

---

## Exemple d'usage

```python
from pathlib import Path
from strate_stratum_version_corrector import StratumCorrector

corrector = StratumCorrector(
    index_path=Path("D:/DO/WEB/TOOLS/L0-CANON/GOVERNANCE-HUB/sot/stratum-index.json"),
    dry_run=False,
)
report = corrector.correct_all()
print(report)
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_correct_missing_stratum` | Ajoute stratum manquant | stratum present |
| `test_correct_missing_version` | Ajoute version manquante | version present |
| `test_reorder_version` | Deplace version apres stratum | ordre canonique |
| `test_validate_yaml` | Valide YAML apres correction | yaml.safe_load OK |
| `test_dry_run` | dry_run=True | Aucune modification |
| `test_enum_stratum_valide` | Rejet si stratum hors enum | exit 1 |
| `test_status_active` | Rejet si status != active pour depot actif | exit 1 |
| `test_repo_string` | Rejet si repo est un dict | exit 1 |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3001   Chaque fichier corrige passe yaml.safe_load                         |
| P-3002   ordre canonique respecte dans tous les fichiers traites             |
| P-3003   Aucun fichier source supprime                                       |
| P-3004   stratum valide contre l'enum des strates (P1)                       |
| P-3005   status: active pour les depots actifs                               |
| P-3006   repo est une string, jamais un dict                                 |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | correction-tracker genere sans erreur |
| [OK] | P-3001, P-3002, P-3003 passent |
| [OK] | Rapport de correction exhaustif |

---

## Rollback

Restaurer chaque fichier depuis sa sauvegarde faite avant modification, ou via
`git checkout -- <fichier>`.

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json`
- `C:\Users\GG\.kilocode\rules\hotl-execution-guardrails.md`
- `C:\Users\GG\.kilocode\rules\explicit-path-compliance.md`
