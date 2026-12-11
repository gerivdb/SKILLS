# SKILL — cline-dev-citizen

## Description
Compétence L4 de wrapper pour le citizen `CLINE-DEV` (agent développeur augmenté). Permet à Cline d'écrire du code, de déclencher le CI local, de préparer des merges et d'ouvrir/fermer des shards.

## Rôle
Agent de développement augmenté intégré à Kilo dans l'environnement ENV2. Capacités : écriture de code dans un shard isolé, déclenchement du CI local, préparation de merge avec préfixe [GOV], ouverture et fermeture de shards.

## Capacités exposées
- `write_code` — Écriture de code dans un shard isolé
- `run_kiva_ci` — Déclenchement du CI local (KIVA-CLI)
- `merge_prepare` — Préparation de merge avec préfixe [GOV]
- `shard_open` — Ouverture d'un shard isolé
- `shard_close` — Fermeture d'un shard et publication de kilo.session.close

## Déclencheurs (invoke_when)
- `code_write` — Écriture de code dans un shard
- `test_run` — Déclenchement du CI local
- `git_commit` — Préparation et exécution de commit
- `shard_lifecycle` — Ouverture et fermeture de shards

## Dépendances
- `swarm-leases` — Réservation de baux Swarm pour écriture
- `GATEWAY-MANAGER` — Basculement LLM en cas d'épuisement des crédits Cline Gateway
- `KIVA-CLI` — Exécution du CI local
- `shard-manager` — Gestion des shards (ouverture/fermeture)
- `git-commit` — Commit avec préfixe [GOV]

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM (`swarm_check.py --reserve`) avant toute action sur un repo
- Règle ADR-2026-12-07-001 : toute opération CDP agentique sur le Profil 2 uniquement
- Règle L20 : pas de `Get-ChildItem -Recurse` sans windows-search / Everything
- En V1, pas de push autonome : le push distant nécessite une approbation humaine (géré par `MERGE_KEEPER`)

## Fichiers
- `cline-dev-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen CLINE-DEV
- `cline-dev-citizen-skill.py` — Wrapper Python d'invocation du citizen CLINE-DEV
- `tests/test_cline_dev_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CLINE-DEV-AUTONOMY`
- IntentHash : `0xCLINE_DEV_AUTONOMY_20261211`
