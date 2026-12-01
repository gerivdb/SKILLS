---
type: SKILL
version: 1.0.0
status: active
date: "2026-11-30"
intent_hash: 0xDAX_SKILL_CITIZEN_CROSSCHECK_20261130
layer: L0-CANON
author: gerivdb
source_repo: gerivdb/GATEWAY-MANAGER
source_path: .kilocode/skills/dax-citizen-crosscheck/SKILL.md
path: dax-citizen-crosscheck
name: dax-citizen-crosscheck
description: "Contrôle croisé des citoyens référencés dans DAX_REGISTRE.yaml : vérifie que chaque citoyen référencé existe réellement dans L3-CITIZENS/VEX/vex.yaml."
trigger: dax_citizen_crosscheck
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
uuid: dax-citizen-crosscheck-001
timestamp: "2026-11-30T17:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
wal_reference: "WAL-0x243-DAX-CITIZEN-CROSSCHECK-001"
---

# dax-citizen-crosscheck

## Objectif

Vérifier par contrôle croisé que chaque citoyen référencé dans DAX_REGISTRE.yaml existe réellement dans L3-CITIZENS/VEX/vex.yaml.

## Déclencheur

`dax_citizen_crosscheck` — contrôle de cohérence entre DAX_REGISTRE.yaml et vex.yaml.

## Prérequis

- DAX_REGISTRE.yaml présent
- vex.yaml présent dans L3-CITIZENS/VEX

## GESTE (séquence atomique)

### GESTE-1 — Extraire les références aux citizens

Scanner DAX_REGISTRE.yaml pour trouver toutes les références aux citizens (pattern `citizen-*.yaml` ou `citizen-*`).

### GESTE-2 — Vérifier l'existence dans vex.yaml

Pour chaque référence extraite, vérifier que le citoyen existe dans vex.yaml.

### GESTE-3 — Rapport

Produire un rapport listant : citizens trouvés, citizens manquants, et statut global (validé ou échec).

## Règles d'or

- Si aucun citoyen n'est référencé dans DAX_REGISTRE.yaml, le contrôle est validé par défaut
- Tout citoyen référencé mais absent de vex.yaml fait échouer le contrôle (code de retour 1)

## Preuve d'exécution

- Date/heure : 2026-11-30T17:40:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_CITIZEN_CROSSCHECK_20261130
- Résultat : aucun citoyen référencé dans DAX_REGISTRE.yaml, contrôle validé

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-citizen-crosscheck/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\dax_citizen_crosscheck.py` |
