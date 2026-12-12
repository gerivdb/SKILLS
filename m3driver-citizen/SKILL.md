# SKILL — m3driver-citizen

## Description
Compétence L4 de wrapper pour le citizen `M3_DRIVER` (moteur d'exécution des citoyens L3). Permet à Kilo de lancer et gérer le cycle de vie des citoyens.

## Rôle
Orchestre l'exécution des citoyens L3 : auto-launch, baux Swarm, health check, cycle de vie complet (open → execute → close → index).

## Capacités exposées
- `citizen_auto_launch` — Lancement automatique des citoyens
- `swarm_lease_manage` — Gestion des baux Swarm
- `health_check` — Vérification de santé des citoyens
- `lifecycle_open_close` — Gestion du cycle de vie open/close
- `process_guard` — Protection des processus résidents

## Déclencheurs (invoke_when)
- `citizen_launch` — Lancement d'un citizen
- `citizen_close` — Fermeture d'un citizen
- `swarm_lease_take` — Prise d'un bail Swarm
- `swarm_lease_release` — Libération d'un bail Swarm

## Dépendances
- `SWARM_LEASE_MANAGER` — Gestionnaire de baux Swarm
- `CITIZEN_AUDITOR` — Auditeur de citoyens
- `GOVERNANCE-HUB` — Règles de gouvernance et ADR

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Déclaration VEX préalable obligatoire pour tout processus résident
- Un seul processus par nom de citizen
- Health check avant toute opération

## Fichiers
- `m3driver-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen M3_DRIVER
- `tests/test_m3driver_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-M3-DRIVER-CITIZEN`
- IntentHash : `0xM3_DRIVER_CITIZEN_20261211`
- M3 rôle : `driver`
