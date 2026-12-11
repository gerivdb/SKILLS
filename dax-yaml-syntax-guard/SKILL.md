---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_YAML_SYNTAX_GUARD_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-yaml-syntax-guard/SKILL.md
path: dax-yaml-syntax-guard
name: dax-yaml-syntax-guard
description: "Controle la syntaxe YAML de DAX_REGISTRE.yaml avant toute operation de registre. Valide le parse YAML, detecte les valeurs plain scalar non protegees (ex: captant le caractere ':' dans une valeur non citee), et bloque tout commit si le YAML est invalide."
trigger: dax_yaml_syntax_guard
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-yaml-syntax-guard-001
timestamp: "2026-11-30T06:18:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-YAML-SYNTAX-GUARD-001"
---

# dax-yaml-syntax-guard

## Objectif

Contrôler la syntaxe YAML de `DAX_REGISTRE.yaml` avant toute opération de registre. Le skill bloque tout commit si le fichier YAML est invalide, empêchant les erreurs de parse qui corrompreaient le registre universel des événements de conversation (WAL 0x243).

## Déclencheur

`dax_yaml_syntax_guard` — avant tout commit modifiant `DAX_REGISTRE.yaml` ou toute section de preuve DAX.

## Prérequis

- Python 3.x avec module `yaml` (PyYAML)
- Fichier `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml` présent

## GESTES (séquence atomique)

### GESTE-1 — Parse YAML strict

```python
import yaml
with open(DAX_REGISTRE_PATH, encoding='utf-8') as f:
    data = yaml.safe_load(f)
```
Résultat attendu : aucun `ScannerError`, `ParserError` ou `ConstructorError`.

### GESTE-2 — Détecter valeurs plain scalar non protégées

Scanner chaque valeur scalar contenant `:` non protégé (ex: `ex: capture` doit être `"ex: capture"`). Lever une erreur si détecté.

### GESTE-3 — Décision

- YAML valide → code de retour 0, poursuite autorisée
- YAML invalide → code de retour 1, commit bloqué, message d'erreur affiché

## Règles d'or

- Un YAML invalide bloque le commit (fail-closed)
- Aucune valeur plain scalar contenant `:` non protégée
- Le garde-fou s'applique avant toute opération de registre DAX

## Preuve d'exécution

- Date/heure : 2026-11-30T06:18:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_YAML_SYNTAX_GUARD_20261130
- Exemple validé : DAX_REGISTRE.yaml corrigé ligne 77, parse YAML avec code de retour 0

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-yaml-syntax-guard/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-yaml-syntax-guard/dax_yaml_syntax_guard.py` |
| Registre cible | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\DAX_REGISTRE.yaml` |
