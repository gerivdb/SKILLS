# SKILL — swarm-lease-manager-citizen

## Description
Compétence L4 de wrapper pour le citizen `SWARM_LEASE_MANAGER` (gestionnaire de baux Swarm ENV2). Permet à Cline d'obtenir et de libérer des baux d'écriture pour ses opérations de modification.

## Rôle
Citizen de gestion des baux Swarm. Responsable de l'allocation et de la libération des baux d'écriture pour les opérations de modification dans l'environnement ENV2.

## Capacités exposées
- `lease_take` — Prise d'un bail Swarm pour écriture
- `lease_release` — Libération d'un bail Swarm
- `lease_status` — Vérification du statut d'un bail
- `lease_renew` — Renouvellement d'un bail existant

## Déclencheurs (invoke_when)
- `swarm_lease_take` — Prise d'un bail Swarm
- `swarm_lease_release` — Libération d'un bail Swarm
- `swarm_lease_status` — Vérification du statut d'un bail

## Dépendances
- `SWARM` — Registre des baux Swarm
- `kilo.jsonc` — Configuration Kilo (mcp.swarm-leases)

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo
- Règle ADR-2026-12-07-001 : toute opération CDP agentique sur le Profil 2 uniquement

## Fichiers
- `swarm-lease-manager-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen SWARM_LEASE_MANAGER
- `swarm-lease-manager-citizen-skill.py` — Wrapper Python d'invocation du citizen SWARM_LEASE_MANAGER
- `tests/test_swarm_lease_manager_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CLINE-DEV-AUTONOMY`
- IntentHash : `0xSWARM_LEASE_MANAGER_CITIZEN_20261211`
