---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_CROSSCHECK_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-skill-crosscheck/SKILL.md
path: dax-skill-crosscheck
name: dax-skill-crosscheck
description: "Contrôle croisé des skills référencés dans DAX_REGISTRE.yaml : vérifie que chaque skill référencé existe réellement dans L4-TOOLS/SKILLS (skills-index.json)."
trigger: dax_skill_crosscheck
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-skill-crosscheck-001
timestamp: "2026-11-30T17:35:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-SKILL-CROSSCHECK-001"
---

# dax-skill-crosscheck

## Objectif

Vérifier par contrôle croisé que chaque skill référencé dans DAX_REGISTRE.yaml existe réellement dans L4-TOOLS/SKILLS (skills-index.json).

## Déclencheur

`dax_skill_crosscheck` — contrôle de cohérence entre DAX_REGISTRE.yaml et l'index des skills.

## Prérequis

- DAX_REGISTRE.yaml présent
- skills-index.json présent dans L4-TOOLS/SKILLS

## GESTE (séquence atomique)

### GESTE-1 — Extraire les références aux skills

Scanner DAX_REGISTRE.yaml pour trouver toutes les références aux skills (pattern `skill-*.yaml` ou `skill-*`).

### GESTE-2 — Vérifier l'existence dans skills-index.json

Pour chaque référence extraite, vérifier que le skill existe dans skills-index.json.

### GESTE-3 — Rapport

Produire un rapport listant : skills trouvés, skills manquants, et statut global (validé ou échec).

## Règles d'or

- Si aucun skill n'est référencé dans DAX_REGISTRE.yaml, le contrôle est validé par défaut
- Tout skill référencé mais absent de skills-index.json fait échouer le contrôle (code de retour 1)

## Preuve d'exécution

- Date/heure : 2026-11-30T17:35:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_CROSSCHECK_20261130
- Résultat : aucune compétence référencée dans DAX_REGISTRE.yaml, contrôle validé

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-skill-crosscheck/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_skill_crosscheck.py` |
