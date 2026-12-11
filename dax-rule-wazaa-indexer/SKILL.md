---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-11"
intent_hash: 0xDAX_SKILL_RULE_WAZAA_INDEXER_20261211
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/dax-rule-wazaa-indexer/SKILL.md
path: dax-rule-wazaa-indexer
name: dax-rule-wazaa-indexer
description: "Indexation des regles invariantes du validateur dax-rule-validator sur le bus WAZAA. Lit la table rules de dax_sot.db en lecture seule, calcule le hash SHA-256 de chaque regle, publie un evenement WAZAA par regle (topic L4-TOOLS/DAX/rules/indexed, msg_type GUARD, strate L4) et inscrit chaque evenement dans l'audit chain WAZAA avec preuve materielle (hash + timestamp UTC)."
trigger: dax_rule_indexation
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: dax-rule-wazaa-indexer-001
timestamp: "2026-12-11T23:30:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x243-DAX-RULE-WAZAA-INDEXER-001"
---

# dax-rule-wazaa-indexer

## Objectif

Indexer les regles invariantes du validateur dax-rule-validator sur le bus d'evenements WAZAA (ENV2), avec preuve materielle (hash SHA-256 du contenu de chaque regle + horodatage UTC) inscrite dans l'audit chain tamper-evident.

Ce skill encapsule la logique metier pure d'indexation : lecture de dax_sot.db (table rules), calcul du deterministe sha256(rule_id|description|severity|source_file), publication d'un evenement WAZAA par regle, et inscription dans l'audit chain + persistent store local. Il est invoque par le citizen citizen-wazaa-rule-indexer (L3_EMERGENCE) et peut etre reutilise independamment (tests, gates CI locaux, autres citizens).

## Declencheur

dax_rule_indexation — indexation des regles invariantes DAX sur le bus WAZAA.

## Prérequis

- dax_sot.db present avec la table rules (13 regles dont RULE-M3-CYCLE-005)
- Repertoire D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src accessible (modules bus.message, bus.audit_chain, bus.persistent_store)
- Python 3.x

## Dépendances (skills requis)

| Skill | Objet |
|-------|-------|
| citizen-wazaa-rule-indexer | Citizen L3_EMERGENCE qui invoque ce skill (orchestration) |

## GESTES (sequence atomique)

### GESTE-1 — Ouverture de la base DAX en lecture seule

Ouvrir dax_sot.db avec URI file:<chemin>?mode=ro (acces en lecture seule, pas de modification de la SOT).

### GESTE-2 — Lecture des regles

Lire toutes les lignes de la table rules (rule_id, description, source_file, severity, updated_at), triees par rule_id.

### GESTE-3 — Calcul du hash SHA-256

Pour chaque regle, calculer le hash deterministe :
sha256(f"{rule_id}|{description}|{severity}|{source_file}") (encodage UTF-8).

### GESTE-4 — Generation de l'horodatage UTC

Generer indexed_at_utc au format ISO-8601 UTC.

### GESTE-5 — Publication WAZAA

Construire un WazaaMessage (topic L4-TOOLS/DAX/rules/indexed, msg_type GUARD, source dax-rule-validator, target WAZAA-BUS, strate L4, payload avec hash + timestamp + rule_db_path, validator_version, wal_trace) et l'inscrire dans l'audit chain + le persistent store.

### GESTE-6 — Verification d'integrite

Verifier que l'audit chain est intacte (verify_chain() sans erreur) après toutes les publications.

## Regles d'or

- Acces en lecture seule a dax_sot.db (pas de modification de la SOT DAX)
- Hash deterministe et reproductible pour une regle donnee
- Horodatage UTC ISO-8601 obligatoire
- Audit chain tamper-evident verifiee après publication
- Retour code 0 si toutes publiees, code 1 si echec

## Preuve d'execution

- Date/heure : 2026-12-11T23:30:00Z
- WAL : 0x243
- IntentHash : 0xDAX_SKILL_RULE_WAZAA_INDEXER_20261211
- 13 regles indexees (dont RULE-M3-CYCLE-005), audit chain intacte

## Fichiers associes

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-rule-wazaa-indexer\SKILL.md |
| Script | D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-rule-wazaa-indexer\dax_rule_wazaa_indexer.py |
| Citizen invoquant | D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\citizen-wazaa-rule-indexer\run.py |
