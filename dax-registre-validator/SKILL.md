---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_REGISTRE_VALIDATOR_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-registre-validator/SKILL.md
path: dax-registre-validator
name: dax-registre-validator
description: "Valide DAX_REGISTRE.yaml (parse YAML, conformité schéma, cohérence étapes plan/résultats, présence des hashs SHA-256 et horodatages UTC). Bloque les non-conformités avant commit."
trigger: dax_registre_validator
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-registre-validator-001
timestamp: "2026-11-30T05:21:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-REGISTRE-VALIDATOR-001"
---

# dax-registre-validator

## Objectif

Valider le fichier `DAX_REGISTRE.yaml` du registre universel des événements de conversation (WAL 0x243). Vérifie :
1. Le YAML est parseable (aucune erreur de syntaxe, valeurs protégées par guillemets)
2. Le schéma contient tous les champs obligatoires (event_id, conversation_id, service, event_name, event_category, trigger_observable, signal_to_watch, evidence, status, created_at_utc, updated_at_utc, source)
3. La cohérence entre `plan_action` (étapes déclarées) et les sections de résultats (`resultats_*`)
4. La présence des hashs SHA-256 et horodatages UTC dans les preuves
5. Le statut global est cohérent avec les résultats individuels

## Déclencheur

Avant tout commit modifiant `DAX_REGISTRE.yaml` ou toute section de preuve DAX.

## Prérequis

- Python 3.x avec module `yaml` (PyYAML)
- Fichier `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml` présent

## GESTES (séquence atomique)

### GESTE-1 — Parse YAML

```python
import yaml
with open(DAX_REGISTRE_PATH, encoding='utf-8') as f:
    data = yaml.safe_load(f)
```
Résultat attendu : aucun `ScannerError`, `ParserError` ou `ConstructorError`.

### GESTE-2 — Vérification schéma

Vérifier la présence de `registre.schema.champs` avec tous les champs obligatoires, et `registre.status` valide parmi `[valide_sur_ENV2, en_construction, deprecie]`.

### GESTE-3 — Cohérence plan_action / résultats

Pour chaque étape de `registre.plan_action` marquée `FAIT`, vérifier qu'une section `resultats_*` correspondante existe avec des données de preuve.

### GESTE-4 — Vérification preuves

Pour chaque section `resultats_*`, vérifier la présence de `timestamp_utc` (ISO-8601) et `dom_hash_sha256` ou `hash_avant`/`hash_apres` selon le type de résultat.

## Règles d'or

- Toute ligne DAX doit pouvoir être vérifiée sur plusieurs essais avant d'être considérée comme stable (règle d'or DAX)
- Un YAML invalide bloque le commit (fail-closed)
- Aucune valeur plain scalar contenant `:` non protégée (ex: `ex: capture` doit être `"ex: capture"`)

## Preuve d'exécution

- Date/heure : 2026-11-30T05:21:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_REGISTRE_VALIDATOR_20261130
- Fichier validé : `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml`

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Script validation | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_registre_validator.py` (à créer) |
| Registre | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml` |
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-registre-validator/SKILL.md` |
