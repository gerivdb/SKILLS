---
type: SKILL
name: m3-template-compiler
version: "1.0.0"
intent_hash: 0xM3_TEMPLATE_COMPILER_SKILL_20261203
wal_reference: 0x243
stratum: L4-TOOLS
status: active
entity_type: m3-skill
description: |
  Compile les spécifications ENV3 (Keep.causal) en artefacts ENV2 vérifiables
  via templates YAML type CMake. Lit une définition d'entité et produit le
  fichier cible ENV2 avec hash SHA-256, timestamp UTC et chemin absolu.
inputs:
  - template_path
  - entity_id
  - entity_type
  - target_path
  - variables (map)
outputs:
  - artefact_path
  - hash_sha256
  - verified_utc
  - status (VERIFIED_DISK_ENV2 | MISSING_ENV2 | SUBSTITUTE_ENV2 | EMPTY)
constraints:
  - respect_bdcp: true
  - local_execution_only: true
  - pwsh_version: 7
  - hash_required: true
  - atomic_commit_max_files: 3
anti_primitive: anti-template-compiler (génération sans hash, sans trace, sans vérification disque)
third_party: SYNX
proof_ref: cybernetic-mapping-registry.yaml
---

# Skill m3-template-compiler

## Rôle
Compiler les spécifications ENV3 (Keep.causal) en artefacts ENV2 vérifiables via templates YAML type CMake (find_package / configure_file / cibles typées).

## Entrée
- `template_path` : chemin du template YAML
- `entity_id` : identifiant canonique de l'entité
- `entity_type` : type M3 (m3-skill, m3-cube, m3-driver, m3-tree, m3-branch, m3-synapse, m3-loops, dlq, anti-primitive, third-party, playground, phagocytose)
- `target_path` : chemin cible ENV2 du fichier à générer
- `variables` : map de variables à injecter dans le template

## Sortie
- `artefact_path` : chemin du fichier généré sur disque ENV2
- `hash_sha256` : empreinte SHA-256 du fichier généré
- `verified_utc` : horodatage de vérification
- `status` : VERIFIED_DISK_ENV2 | MISSING_ENV2 | SUBSTITUTE_ENV2 | EMPTY

## Contraintes
- Respect BDCP : aucune requête réseau directe
- Exécution locale ENV2 uniquement (pwsh 7)
- Hash SHA-256 obligatoire avant promotion
- Commit atomique (max 3 fichiers par commit)

## Usage
```powershell
pwsh -NoProfile -WindowStyle Hidden -File m3-template-compiler.ps1 `
  -TemplatePath "templates/dax-table-template.yaml" `
  -EntityId "CUBE_COMPILER" `
  -EntityType "third-party" `
  -TargetPath "D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\cybernetic-mapping-registry.yaml" `
  -Variables @{ entity_id="CUBE_COMPILER"; entity_type="third-party"; mapping_mode="TRANSPOSE" }
```
