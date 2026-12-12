---
type: SKILL
name: m3-meta-audit-manager
version: 0.1.0
status: active
intent_hash: 0xM3_META_AUDIT_MANAGER_20261202
description: Gestionnaire d'audit méta M3 : exécute et consolide les détections méta (SKILLS, GOVERNANCE-HUB, LOOPX). Publie les anomalies détectées (routine_missing, dérives) sur le bus WAZAA.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-meta-audit-manager
trigger: meta, audit, detection, anomaly, routine_missing, drift
anti_trigger: push, gh, github_actions, remote
author: kilo
references:
  - contract_m3.json
  - rule-dom-empiricism
  - explicit-path-compliance
usage: python m3_meta_audit_manager.py --scan_scope <scan_scope_json> --out <meta_findings_report_json>
---

# Manager M3 — Meta Audit Manager

## Rôle unique
Exécuter et consolider les détections méta (SKILLS, GOVERNANCE-HUB, LOOPX).

## Interface d'entrée / sortie
- Entrée : `scan_scope` (targets, baseline_hash)
- Sortie : `meta_findings_report`

## Traçabilité WAZAA & preuve
Publie les anomalies détectées (routine_missing, dérives) sur le bus WAZAA.

## Fichiers
- `SKILL.md` : ce document
- `contract_m3.json` : contrat d'interface commun (partagé)
- `m3_meta_audit_manager.py` : script d'exécution (à créer)

## Règles respectées
- `explicit-path-compliance` : chemins absolus uniquement
- `filesystem-proof-over-cli-negative` : preuve matérielle > preuve CLI
- `git-atomic-commit` : 1 livrable = 1 commit
