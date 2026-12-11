# SKILL — citizen-auditor-citizen

## Description
Compétence L4 de wrapper pour le citizen `CITIZEN_AUDITOR` (audit des citoyens existants). Permet à Cline de vérifier la conformité des citoyens aux règles de gouvernance et de détecter les dérives.

## Rôle
Citizen d'audit des citoyens. Vérifie la conformité des citoyens aux règles de gouvernance et détecte les dérives.

## Capacités exposées
- `citizen_audit` — Audit de citoyen
- `config_audit` — Audit de configuration de citoyen
- `skill_audit` — Audit de skill de citoyen
- `governance_audit` — Audit de gouvernance de citoyen

## Déclencheurs (invoke_when)
- `citizen_audit` — Audit de citoyen
- `config_audit` — Audit de configuration de citoyen
- `skill_audit` — Audit de skill de citoyen
- `governance_audit` — Audit de gouvernance de citoyen

## Dépendances
- `CITIZENS.yaml` — Registre des citoyens
- `REGISTRY.yaml` — Registre des citizens
- `GOVERNANCE-HUB` — Gouvernance centrale

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo

## Fichiers
- `citizen-auditor-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen CITIZEN_AUDITOR
- `citizen-auditor-citizen-skill.py` — Wrapper Python d'invocation du citizen CITIZEN_AUDITOR
- `tests/test_citizen_auditor_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CITIZEN-AUDITOR`
- IntentHash : `0xCITIZEN_AUDITOR_20261211`
