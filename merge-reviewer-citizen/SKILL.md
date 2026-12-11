# SKILL — merge-reviewer-citizen

## Description
Compétence L4 de wrapper pour le citizen `MERGE_REVIEWER` (revue de code automatique). Permet à Cline de faire reviewer ses modifications de code avant merge.

## Rôle
Citizen de revue de code. Analyse les diffs, détecte les problèmes de qualité, de sécurité et de performance, et produit un verdict (approve/reject/request_changes).

## Capacités exposées
- `code_review` — Revue de code et analyse de qualité
- `code_analyze` — Analyse statique du code
- `security_scan` — Analyse de sécurité du code
- `performance_review` — Analyse de performance du code

## Déclencheurs (invoke_when)
- `code_review` — Demande de revue de code
- `code_analyze` — Demande d'analyse statique
- `security_scan` — Demande d'analyse de sécurité
- `performance_review` — Demande d'analyse de performance

## Dépendances
- `code-reviewer` — Outil de revue de code
- `git-diff` — Outil de comparaison de diffs
- `static-analysis` — Outil d'analyse statique

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo

## Fichiers
- `merge-reviewer-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen MERGE_REVIEWER
- `merge-reviewer-citizen-skill.py` — Wrapper Python d'invocation du citizen MERGE_REVIEWER
- `tests/test_merge_reviewer_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CLINE-DEV-AUTONOMY`
- IntentHash : `0xMERGE_REVIEWER_CITIZEN_20261211`
