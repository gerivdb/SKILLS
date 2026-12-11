---
type: SKILL
name: m3-vscode-bridge-manager
version: 0.1.0
status: active
intent_hash: 0xM3_VSCODE_BRIDGE_MANAGER_20261202
description: Gestionnaire de pont VS Code M3 : projette les balises/événements L4-TOOLS/SKILLS/shard.{playground} vers l'affichage VS Code. Maintient la correspondance event_id ↔ sha256 ↔ balise affichée dans VS Code.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-vscode-bridge-manager
trigger: vscode, bridge, tag, view, display, waaza
anti_trigger: push, gh, github_actions, remote
author: kilo
references:
  - contract_m3.json
  - rule-dom-empiricism
  - explicit-path-compliance
usage: python m3_vscode_bridge_manager.py --wazaa_shard_event <event_json> --out <vscode_tag_view_state_json>
---

# Manager M3 — VS Code Bridge Manager

## Rôle unique
Projeter les balises/événements `L4-TOOLS/SKILLS/shard.{playground}` vers l'affichage VS Code.

## Interface d'entrée / sortie
- Entrée : `wazaa_shard_event`
- Sortie : `vscode_tag_view_state`

## Traçabilité WAZAA & preuve
Maintient la correspondance event_id ↔ sha256 ↔ balise affichée dans VS Code.

## Fichiers
- `SKILL.md` : ce document
- `contract_m3.json` : contrat d'interface commun (partagé)
- `m3_vscode_bridge_manager.py` : script d'exécution (à créer)

## Règles respectées
- `explicit-path-compliance` : chemins absolus uniquement
- `filesystem-proof-over-cli-negative` : preuve matérielle > preuve CLI
- `git-atomic-commit` : 1 livrable = 1 commit
