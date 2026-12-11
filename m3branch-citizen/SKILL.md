# SKILL — m3branch-citizen

## Description
Compétence L4 de wrapper pour le citizen `M3_BRANCH` (discipline de branche Git). Permet à Kilo de vérifier la discipline de branche avant tout push.

## Rôle
Applique la discipline de gestion des branches Git : branche feat/<slug> depuis main, pas de push direct sur main, nettoyage des branches mergees.

## Capacités exposées
- `branch_validate` — Validation de la branche courante
- `push_safety_check` — Vérification de sécurité avant push
- `merge_cleanup` — Nettoyage des branches mergees
- `atomic_commit_check` — Vérification des commits atomiques

## Déclencheurs (invoke_when)
- `git_push` — Avant tout push Git
- `branch_create` — Création d'une nouvelle branche
- `session_closeout` — Nettoyage en fin de session

## Dépendances
- `KIVA-CLI` — CI local et pré-flight
- `ECOS-CLI` — Outils ECOS
- `GOVERNANCE-HUB` — Règles de gouvernance et ADR

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force` sans vérification
- Branche feat/<jurisdiction>-<slug>-<id> depuis main
- Commits atomiques (max 3 fichiers par commit)

## Fichiers
- `m3branch-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen M3_BRANCH
- `tests/test_m3branch_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-M3-BRANCH-CITIZEN`
- IntentHash : `0xM3_BRANCH_CITIZEN_20261211`
- M3 rôle : `branch`
