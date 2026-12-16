---
type: SKILL
version: 1.0.0
status: active
intent_hash: 0xAGENT_IDENTITY_PREFLIGHT_20261215
name: agent-identity-preflight
strate: L4-TOOLS
owner: L4-TOOLS
profil: TOOL
description: Charge et valide le manifeste d'identité de l'agent courant avant toute action (V-0-pre du KILO SHARD BOOT).
trigger: "V-0-pre, agent-identity-load, boot shard, avant toute mutation"
---

# Skill agent-identity-preflight

## Objet
Charger et valider le manifeste d'identité de l'agent courant avant toute action, conformément à V-0-pre du KILO SHARD BOOT. Bloque le boot si le manifeste est absent ou invalide.

## Entrées
- Chemin du manifeste d'identité : `<workspace>/.kilo/identities/<agent_id>.identity.json`
- Schéma : `<workspace>/.kilo/identities/agent-identity.schema.json`

## Sorties
- Identité de l'agent affichée (agent, version, rôle, vocation, env, shard, write_policy)
- Hash SHA-256 du manifeste + timestamp UTC comme preuve matérielle
- Code de sortie 0 si valide, non-zéro si invalide/absent

## Invariants
- Zéro écriture dans L0-CANON / NEXUS
- Fail-closed : boot bloqué si manifeste absent ou invalide
- Preuve matérielle : hash SHA-256 + timestamp UTC

## Script
`agent-identity-load.ps1`

## Référence ADR
- Règle : KILO_SHARD_BOOT (V-0-pre)
- Référence ADR : ADR-0218-strate-coordination-dax.md
