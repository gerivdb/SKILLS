---
type: SKILL
name: m3-p1p7-loop-manager
version: 0.1.0
status: active
intent_hash: 0xM3_P1P7_LOOP_MANAGER_20261202
description: Gestionnaire de boucle P1-P7 M3 : pilote les transitions P1→P7 et le refus de clôture (P1bis) sur les artefacts de shard. Journalise chaque transition de phase sur WAZAA + registre DAX / MIMIR.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-p1p7-loop-manager
trigger: p1p7, loop, phase, transition, p1bis, cycle, mimic
anti_trigger: push, gh, github_actions, remote
author: kilo
references:
  - contract_m3.json
  - rule-dom-empiricism
  - explicit-path-compliance
usage: python m3_p1p7_loop_manager.py --cycle_state <cycle_state_json> --out <next_phase_cmd_json>
---

# Manager M3 — P1-P7 Loop Manager

## Rôle unique
Piloter les transitions P1→P7 et le refus de clôture (P1bis) sur les artefacts de shard.

## Interface d'entrée / sortie
- Entrée : `cycle_state` (cycle_id, phase, verdict, metrics)
- Sortie : `next_phase_cmd`

## Traçabilité WAZAA & preuve
Journalise chaque transition de phase sur WAZAA + registre DAX / MIMIR.

## Fichiers
- `SKILL.md` : ce document
- `contract_m3.json` : contrat d'interface commun (partagé)
- `m3_p1p7_loop_manager.py` : script d'exécution (à créer)

## Règles respectées
- `explicit-path-compliance` : chemins absolus uniquement
- `filesystem-proof-over-cli-negative` : preuve matérielle > preuve CLI
- `git-atomic-commit` : 1 livrable = 1 commit
