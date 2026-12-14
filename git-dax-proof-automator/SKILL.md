---
name: git-dax-proof-automator
description: >
  Enregistrement automatique des preuves DAX pour toute opération git
  (SHA-256 + timestamp automatique). Calcul automatique du hash et de
  l'horodatage UTC, pas de saisie manuelle.
version: "1.0.0"
status: active
layer: L4
intent_hash: 0xSKILL_GIT_DAX_PROOF_AUTOMATOR_20261212
triggers:
  - "preuve DAX auto"
  - "git dax proof automator"
  - "enregistrement preuve git auto"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: branch_name
    description: "Branche concernée par l'opération"
  - type: action
    description: "Action git (commit, push, merge, pr-create, pr-review, pr-merge)"
  - type: content
    description: "Contenu à hasher (details JSON, SHA de commit, ou diff texte)"
  - type: skill
    description: "Skill qui a initié l'opération"
  - type: citizen
    description: "Citizen associé à l'opération"
  - type: status
    description: "Statut de l'opération (ok, blocked, failed)"
outputs:
  - type: sha256
    description: "Hash SHA-256 calculé automatiquement"
  - type: timestamp_utc
    description: "Horodatage ISO-8601 UTC généré automatiquement"
  - type: proof_id
    description: "ID de la preuve enregistrée dans git_proofs"
tools:
  - python
governance:
  adr: ADR-GOVERNANCE-GATE
  primitive: git-dax-proof-primitive
  citizen: git-push-sentinel
---
# Skill : Git DAX Proof Automator

## Description

Enregistrement automatique des preuves DAX (table git_proofs de
skills_database.db) pour toute opération git. Calcule automatiquement le hash
SHA-256 du contenu et l'horodatage UTC, éliminant la saisie manuelle source
d'erreurs.

## When to use

- Après chaque opération git significative (commit, push, merge, PR).
- Pour remplacer la saisie manuelle de `--sha256` et `--timestamp-utc` dans
  `record_git_proof.py`.
- Pour garantir que chaque preuve DAX est complète (hash + timestamp + détails).

## Process

### ÉTAPE-1 — Déterminer le contenu à hasher

Le contenu peut être : les détails JSON de l'opération, le SHA de commit de
merge, ou le texte du diff de la PR.

### ÉTAPE-2 — Calculer le hash SHA-256

```python
import hashlib, json
sha256 = hashlib.sha256(json.dumps(details, sort_keys=True).encode("utf-8")).hexdigest()
```

### ÉTAPE-3 — Générer l'horodatage UTC

```python
from datetime import datetime, timezone
timestamp_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
```

### ÉTAPE-4 — Enregistrer via record_git_proof.py avec mode auto

```powershell
python record_git_proof.py --repo <repo> --branch <branche> --action <action> --auto --skill <skill> --citizen <citizen> --status <status> --details '<JSON>'
```

Avec `--auto`, le hash et le timestamp sont calculés automatiquement par
`record_git_proof.py`.

### ÉTAPE-5 — Vérifier l'enregistrement

Requêter la table `git_proofs` pour confirmer que la preuve est présente avec
sha256 et timestamp_utc non nuls.

## Usage

```powershell
skill-router.ps1 --skill git-dax-proof-automator --repo SKILLS --branch feat/xxx --action pr-merge --skill git-pr-merger --citizen git-push-sentinel --details '{"pr_number":42,"merge_commit_sha":"abc123"}'
```

## Anti-patterns

- Saisir manuellement le hash SHA-256 (source d'erreurs, pas de preuve opposable).
- Oublier l'horodatage UTC (impossibilité d'auditer temporellement).
- Enregistrer une preuve sans details JSON (preuve incomplète).

## References

- **Primitive** : `L0-CANON\RULES\primitives\git-dax-proof-primitive.yaml`
- **Script** : `L1-INFRA\DAX\scripts\record_git_proof.py` (mode --auto)
- **Citizen** : `citizens/git-push-sentinel/validate.py`
