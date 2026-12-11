# SKILL — kilo-config-guardian-citizen

## Description
Compétence L4 de wrapper pour le citizen `KILO_CONFIG_GUARDIAN` (surveillance de kilo.jsonc en temps réel). Détecte les dérives de configuration et alerte en cas de non-conformité.

## Rôle
Citizen de surveillance de configuration. Vérifie que kilo.jsonc respecte le schéma JSON Schema et détecte les dérives de configuration.

## Capacités exposées
- `config_validate` — Validation de configuration kilo.jsonc
- `config_drift_detect` — Détection de dérive de configuration
- `config_guard` — Garde-fou de configuration
- `schema_validate` — Validation de schéma JSON

## Déclencheurs (invoke_when)
- `kilo_config_fix` — Correction de configuration kilo.jsonc
- `schema_validation` — Validation de schéma de configuration
- `config_drift` — Détection de dérive de configuration

## Dépendances
- `kilo.jsonc` — Configuration Kilo
- `kilo.schema.json` — Schéma JSON Schema de kilo.jsonc
- `validate_config_schema.ps1` — Validateur de configuration

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo

## Fichiers
- `kilo-config-guardian-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen KILO_CONFIG_GUARDIAN
- `kilo-config-guardian-citizen-skill.py` — Wrapper Python d'invocation du citizen KILO_CONFIG_GUARDIAN
- `tests/test_kilo_config_guardian_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CLINE-DEV-AUTONOMY`
- IntentHash : `0xKILO_CONFIG_GUARDIAN_CITIZEN_20261211`
