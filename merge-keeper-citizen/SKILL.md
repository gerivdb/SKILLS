# SKILL — merge-keeper-citizen

## Description
Compétence L4 de wrapper pour le citizen `MERGE_KEEPER` (gardien d'autonomie du merge ENV2). Vérifie qu'aucun push distant n'est effectué sans approbation humaine intermédiaire en V1.

## Rôle
Gardien de l'autonomie du merge Cline-DEV. Vérifie qu'aucun push distant n'est effectué sans approbation humaine intermédiaire. Dépendances : KIVA-CLI, git-commit, git-hook-manager.

## Capacités exposées
- `merge_prepare` — Préparation de merge avec préfixe [GOV]
- `merge_validate` — Validation de merge (vérification origin/HEAD == local)
- `merge_block_unauthorized` — Blocage de push non autorisé
- `push_gate` — Contrôle de porte de push

## Déclencheurs (invoke_when)
- `merge_prepare` — Préparation de merge
- `push_attempt` — Tentative de push

## Dépendances
- `KIVA-CLI` — Exécution du CI local
- `git-commit` — Commit avec préfixe [GOV]
- `git-hook-manager` — Vérification des hooks de gouvernance

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo
- Règle ADR-2026-12-07-001 : toute opération CDP agentique sur le Profil 2 uniquement
- En V1, pas de push autonome : le push distant nécessite une approbation humaine (géré par MERGE_KEEPER)

## Fichiers
- `merge-keeper-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen MERGE_KEEPER
- `merge-keeper-citizen-skill.py` — Wrapper Python d'invocation du citizen MERGE_KEEPER
- `tests/test_merge_keeper_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-MERGE-KEEPER`
- IntentHash : `0xMERGE_KEEPER_CITIZEN_20261211`
