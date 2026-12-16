---
type: SKILL
version: 1.0.0
status: active
intent_hash: 0xEVIDENCE_GOVERNANCE_20261215
name: evidence-governance
strate: L4-TOOLS
owner: L4-TOOLS
profil: TOOL
description: Gouvernance des preuves — hash SHA-256 + timestamp UTC sur chaque écriture, enregistrement DAX, mise à jour EVIDENCE.md.
trigger: "toute écriture, injection, persistance, preuve matérielle opposable"
---

# Skill evidence-governance

## Objet
Garantir que chaque écriture produit une preuve matérielle opposable : hash SHA-256 du contenu, timestamp UTC ISO-8601, entrée DAX, mise à jour d'EVIDENCE.md.

## Règles obligatoires
- Chaque écriture : hash SHA-256 + timestamp UTC
- Entrée DAX dans la table `proofs` de `skills_database.db`
- Mise à jour d'`EVIDENCE.md` avec sortie brute, code de sortie, fichiers modifiés
- Champ `hash_sha256_evidence` du frontmatter = hash recalculé sur le fichier actuel
- Interdiction d'auto-référence : le hash du fichier ne doit pas être stocké dans son propre frontmatter

## Script
`record-evidence.ps1`

## Référence ADR
- Règle : Filesystem Proof Over CLI Negative
- Règle : Skills Lifecycle Governance (EVIDENCE.md)
- Référence ADR : ADR-2026-09-28-001-FILESYSTEM-PROOF-OVER-CLI-NEGATIVE
