---
name: rule-version-manager
description: >
  Gestionnaire de versions et rollback des règles de prévention. Permet d'activer,
  de rejeter et de rollbacker une règle vers une version précédente (candidate),
  avec conservation d'un historique des changements de statut dans
  prevention-rules.json (versioning.history).
version: "1.0.0"
status: active
intent_hash: 0xRULE_VERSION_MANAGER_20261213
author: gerivdb
source_repo: gerivdb/GeriCode
source_path: .kilo/skills/rule-version-manager/SKILL.md
triggers:
  - "versioning regles prevention"
  - "rule-version-manager"
  - "rollback regle"
tools:
  - read
  - bash
citizen: "ECOSYSTEM-BRAIN"
layer: "L4"
---

# Skill - rule-version-manager

> **Verdict** : **SKILL D'EXECUTION** - Gestionnaire de versions et rollback des règles de prévention.

---

## Objectif

Consulter `prevention-rules.json`, activer, rejeter ou rollbacker une règle de
prévention, et conserver un historique des changements de statut dans
`versioning.history`. Permet de revenir rapidement sur une règle régressée sans
perdre l'historique.

---

## Declencheur

- Règle candidate à activer après validation par prevention-rule-tester
- Règle active régressée à rollbacker
- Audit périodique des statuts de règles (`--lister`)

---

## Entrees

| Entree | Type | Description |
|--------|------|-------------|
| `--lister` | flag | Lister les règles et statuts |
| `--activer <id>` | str | Activer une règle candidate |
| `--rejeter <id>` | str | Rejeter une règle |
| `--rollback <id>` | str | Rollbacker une règle active vers candidate |
| `--version <n>` | int | Version cible (réservé) |
| `--regles <chemin>` | Path | prevention-rules.json (défaut C0) |

---

## Sorties

| Sortie | Type | Description |
|--------|------|-------------|
| `prevention-rules.json` | file | Règles avec statuts mis à jour + historique |
| Code de sortie | int | 0 = opération terminée |

---

## Regles

1. Une règle ne peut être activée que depuis le statut `candidate`.
2. Le rollback remet une règle active en `candidate`.
3. Chaque changement est consigné dans `versioning.history` (dernières 100 entrées).
4. `generated_at_utc` est mis à jour à chaque écriture.

---

## Exemple d'usage

```bash
python rule_version_manager.py --lister
# Version : 1.0.0
# Règles : 6
#   - P-STATUS-UPPERCASE : active

python rule_version_manager.py --rollback P-STATUS-UPPERCASE
# Règle P-STATUS-UPPERCASE rollbackée vers candidate
```

---

## Tests

| Test | Description | Attend |
|------|-------------|--------|
| `test_lister` | Affiche les règles et statuts | exit 0 |
| `test_activer` | candidate → active | status active |
| `test_rejeter` | active → rejected | status rejected |
| `test_rollback` | active → candidate | status candidate |

---

## Probes

```ascii
+-----------------------------------------------------------------------------+
| PROBE    CONDITION -> COMPORTEMENT ATTENDU                                   |
+-----------------------------------------------------------------------------+
| P-3070   Listage des règles et statuts                                       |
| P-3071   Activation candidate → active                                       |
| P-3072   Rejet active → rejected                                             |
| P-3073   Rollback active → candidate                                         |
| P-3074   Historique versioning conservé                                      |
+-----------------------------------------------------------------------------+
```

---

## Criteres

| Criteres | Description |
|----------|-------------|
| [OK] | P-3070, P-3071, P-3072, P-3073, P-3074 passent |
| [OK] | `--lister`, `--activer`, `--rejeter`, `--rollback` fonctionnent |

---

## References

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\prevention-rules.json`
