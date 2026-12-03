---
type: SKILL
name: m3-citizen
version: "1.0.0"
intent_hash: 0xM3_CITIZEN_SKILL_20261203
wal_reference: 0x243
stratum: L4-TOOLS
status: active
entity_type: m3-skill
description: |
  Crée un citoyen VEX complet (vex.yaml + run.ps1 + README.md) à partir d'une
  déclaration d'entité du registre cybernetic-mapping-registry.yaml.
inputs:
  - entity_id
  - entity_type
  - target_repo
  - target_path
  - intent_hash (optionnel)
  - proof_status (NON_VERIFIED | VERIFIED_DISK_ENV2 | ...)
outputs:
  - citizen_dir
  - vex_path
  - run_path
  - readme_path
constraints:
  - respect_bdcp: true
  - local_execution_only: true
  - pwsh_version: 7
  - atomic_commit_max_files: 3
anti_primitive: anti-citizen (citizen sans preuve, sans vex.yaml, sans run.ps1)
third_party: SPLIT
proof_ref: cybernetic-mapping-registry.yaml
---

# Skill m3-citizen

## Rôle
Crée un citoyen VEX complet (vex.yaml + run.ps1 + README.md) à partir d'une
déclaration d'entité du registre cybernetic-mapping-registry.yaml.

## Entrée
- `entity_id` : identifiant canonique de l'entité
- `entity_type` : type M3 (m3-skill, m3-cube, m3-driver, m3-tree, m3-branch, m3-synapse, m3-loops, dlq, anti-primitive, third-party, playground, phagocytose)
- `target_repo` : nom du repo cible (gerivdb/XXX)
- `target_path` : chemin cible ENV2 du fichier à gérer
- `intent_hash` : hash d'intent (optionnel)
- `proof_status` : statut de preuve (NON_VERIFIED | VERIFIED_DISK_ENV2 | PARTIAL_VERIFIED | DECLARED_ENV3)

## Sortie
- `citizen_dir` : répertoire du citizen créé
- `vex_path` : chemin du fichier vex.yaml
- `run_path` : chemin du fichier run.ps1
- `readme_path` : chemin du fichier README.md

## Contraintes
- Respect BDCP : aucune requête réseau directe
- Exécution locale ENV2 uniquement (pwsh 7)
- Commit atomique (max 3 fichiers par commit)

## Usage
```powershell
pwsh -NoProfile -WindowStyle Hidden -File m3-citizen-generator.ps1 `
  -EntityId "CUBE_COMPILER" `
  -EntityType "third-party" `
  -TargetRepo "gerivdb/CTULU" `
  -TargetPath "L4-TOOLS/CTULU/tools/cube-compiler/compile-cubes.ps1" `
  -ProofStatus "VERIFIED_DISK_ENV2"
```
