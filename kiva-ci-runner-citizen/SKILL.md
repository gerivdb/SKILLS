# SKILL — kiva-ci-runner-citizen

## Description
Compétence L4 de wrapper pour le citizen `KIVA_CI_RUNNER` (exécution CI locale via KIVA-CLI). Permet à Cline de déclencher le CI local (KIVA-CLI) pour valider ses modifications de code.

## Rôle
Citizen de gestion du CI local. Déclenche les tests et builds via KIVA-CLI pour valider les modifications de code avant merge.

## Capacités exposées
- `run_kiva_ci` — Déclenchement du CI local (KIVA-CLI)
- `run_tests` — Exécution des tests unitaires
- `run_lint` — Exécution du linter
- `run_build` — Exécution du build

## Déclencheurs (invoke_when)
- `test_run` — Déclenchement du CI local
- `run_tests` — Exécution des tests
- `run_lint` — Exécution du linter
- `run_build` — Exécution du build

## Dépendances
- `KIVA-CLI` — Outil de CI local
- `kilo.jsonc` — Configuration Kilo

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo

## Fichiers
- `kiva-ci-runner-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen KIVA_CI_RUNNER
- `kiva-ci-runner-citizen-skill.py` — Wrapper Python d'invocation du citizen KIVA_CI_RUNNER
- `tests/test_kiva_ci_runner_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CLINE-DEV-AUTONOMY`
- IntentHash : `0xKIVA_CI_RUNNER_CITIZEN_20261211`
