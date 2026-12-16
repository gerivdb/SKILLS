---
type: SKILL
version: 1.0.0
status: active
intent_hash: 0xPREFLIGHT_SOTA_HIERARCHY_20261215
name: preflight-sota-hierarchy
strate: L4-TOOLS
owner: L4-TOOLS
profil: TOOL
description: Discipline pré-flights + hiérarchie SOTA — Méta-Engineering → Engineering → Design → Opérations, pas de saut de couche.
trigger: "avant toute opération d'écriture, opération CDP, bind TCP, mutation dépôt"
---

# Skill preflight-sota-hierarchy

## Objet
Imposer la hiérarchie SOTA (Méta-Engineering → Engineering → Design → Opérations) et les pré-flights obligatoires avant toute opération.

## Hiérarchie SOTA
1. Méta-Engineering : contrats, invariants, règles de gouvernance
2. Engineering : implémentation des composants
3. Design : schémas, architectures de données
4. Opérations : exécution, persistance, injection

## Pré-flights obligatoires
- Avant opération CDP : `get_active_profile.py --json` (Profil 2), port 9222 répond
- Avant bind TCP : `preflight_singleton_guard` (port libre, pas de zombie)
- Avant écriture dépôt : lecture croisée Strate↔HUB↔SOT (T-03)
- Fail-closed : opération bloquée si pré-flight échoue

## Script
`preflight-sota.ps1`

## Référence ADR
- Règle : Win32 Singleton Bind
- Règle : Chromium Runtime Invariants
- Référence ADR : ADR-2026-12-07-001-CHROMIUM-PROFILE2-AGENTIQUE
