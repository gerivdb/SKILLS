# SKILL — cline-citizen

## Description
Compétence L4 de wrapper pour le citizen `CLINE` (agent LLM lecture/audit, mode read_only). Permet à Kilo d'invoquer Cline comme un citizen ENV2 via le bureau de compétences.

## Rôle
Agent LLM de lecture, audit et diagnostic dans l'environnement ENV2. Capacités : lecture de fichiers, audit de configuration, diagnostic CDP, analyse d'incident.

## Capacités exposées
- `read_file` — Lecture de fichiers sources et de configuration
- `analyze_incident` — Analyse d'incident et diagnostic de causes racines
- `mcp_invoke` — Invocation d'outils MCP autorisés
- `kilo_config_audit` — Audit de configuration kilo.jsonc
- `citizen_invoke` — Invocation d'autres citizens ENV2

## Déclencheurs (invoke_when)
- `kilo_config_fix` — Correction de configuration kilo.jsonc
- `code_review` — Revue de code existant
- `schema_validation` — Validation de schéma de configuration
- `cdp_diagnostic` — Diagnostic CDP (port 9222, Profil 2)

## Dépendances
- `GOVERNANCE-HUB` — Règles de gouvernance et ADR
- `KILO_CONFIG` — Configuration kilo.jsonc
- `SWARM` — Réservation de baux Swarm
- `ADR_GATEKEEPER` — Gardien des ADR et règles de gouvernance

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo
- Règle ADR-2026-12-07-001 : toute opération CDP agentique sur le Profil 2 uniquement
- Règle L20 : pas de `Get-ChildItem -Recurse` sans windows-search / Everything

## Fichiers
- `cline-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen CLINE
- `cline-citizen-skill.py` — Wrapper Python d'invocation du citizen CLINE
- `tests/test_cline_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CLINE-KILO-INTEGRATION`
- IntentHash : `0xCLINE_KILO_AGENT_20261210`
