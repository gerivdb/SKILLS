---
type: SKILL
name: m3-proof
version: "1.0.0"
intent_hash: 0xM3_PROOF_SKILL_20261203
wal_reference: 0x243
stratum: L4-TOOLS
status: active
entity_type: m3-skill
description: |
  Calcule hash SHA-256, vérifie existence disque, compare avec proof_hash_sha256
  du registre, horodate UTC, met à jour le statut (NON_VERIFIED -> VERIFIED_DISK_ENV2).
inputs:
  - target_path
  - expected_hash (optionnel)
  - registry_path (optionnel, chemin du cybernetic-mapping-registry.yaml)
outputs:
  - hash_sha256
  - verified_utc
  - status (VERIFIED_DISK_ENV2 | MISSING_ENV2 | SUBSTITUTE_ENV2 | NON_VERIFIED | PARTIAL_VERIFIED)
  - drift_detected (bool)
constraints:
  - respect_bdcp: true
  - local_execution_only: true
  - pwsh_version: 7
  - hash_required: true
anti_primitive: anti-proof (déclaration sans preuve, hash inventé, timestamp faux)
third_party: SYNX
proof_ref: cybernetic-mapping-registry.yaml
---

# Skill m3-proof

## Rôle
Calcule hash SHA-256, vérifie existence disque, compare avec proof_hash_sha256
du registre, horodate UTC, met à jour le statut de preuve.

## Entrée
- `target_path` : chemin du fichier à vérifier sur disque ENV2
- `expected_hash` : hash attendu (optionnel, pour détection de drift)
- `registry_path` : chemin du registre cybernetic-mapping-registry.yaml (optionnel)

## Sortie
- `hash_sha256` : empreinte SHA-256 du fichier
- `verified_utc` : horodatage de vérification
- `status` : VERIFIED_DISK_ENV2 | MISSING_ENV2 | SUBSTITUTE_ENV2 | NON_VERIFIED | PARTIAL_VERIFIED
- `drift_detected` : bool (écart entre hash attendu et hash réel)

## Contraintes
- Respect BDCP : aucune requête réseau directe
- Exécution locale ENV2 uniquement (pwsh 7)
- Hash SHA-256 obligatoire avant promotion

## Usage
```powershell
pwsh -NoProfile -WindowStyle Hidden -File m3-proof.ps1 `
  -TargetPath "D:\DO\WEB\TOOLS\L0-CANON\CUBE-A\validate_cube_a.py" `
  -ExpectedHash "3FCDDF3BD3BC02D309BFE0F925B4CDF05790D2E8979698C5E6B14F33098C3D4D"
```
