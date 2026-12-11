---
type: SKILL
name: m3-proof-ledger-manager
version: 0.1.0
status: active
intent_hash: 0xM3_PROOF_LEDGER_MANAGER_20261202
description: Gestionnaire de preuves matérielles M3 : vérifie et scelle les empreintes SHA-256 et horodatages UTC des livrables et rapports. Chaque preuve est attachée aux événements WAZAA et aux rapports JSON.
depot: gerivdb/SKILLS
local_path: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-proof-ledger-manager
trigger: proof, seal, sha256, ledger, evidence, material
anti_trigger: push, gh, github_actions, remote
author: kilo
references:
  - rule-verbatim-fidelity
  - filesystem-proof-over-cli-negative
  - explicit-path-compliance
usage: python m3_proof_ledger_manager.py --artifact <chemin_fichier> --out <rapport_json>
---

# Manager M3 — Proof Ledger

## Rôle unique
Vérifier et sceller les preuves matérielles (hash SHA-256 et horodatage UTC) des livrables et rapports. Chaque preuve est attachée aux événements WAZAA et aux rapports JSON.

## Interface d'entrée / sortie
- Entrée : `artifact_path` (chemin absolu vers le fichier à prouver)
- Sortie : `proof_seal` (sha256, utc, status)

## Traçabilité WAZAA & preuve
Attache chaque empreinte SHA-256 aux événements WAZAA et aux rapports JSON. Utilise `hashlib.sha256` côté machine.

## Fichiers
- `SKILL.md` : ce document
- `m3_proof_ledger_manager.py` : script d'exécution (à créer)

## Règles respectées
- `rule-verbatim-fidelity` : texte restitué intégralement avec hash SHA-256
- `filesystem-proof-over-cli-negative` : preuve matérielle > preuve CLI
- `explicit-path-compliance` : chemins absolus uniquement
