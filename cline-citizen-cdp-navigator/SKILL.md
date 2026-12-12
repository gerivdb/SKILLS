# SKILL — cline-citizen-cdp-navigator

## Description
Compétence L4 de wrapper pour le citizen `CLINE_CDP_NAVIGATOR` (agent de navigation CDP de haut niveau). Permet à Cline d'exprimer des intentions de navigation (cdp_navigate, cdp_extract, cdp_diagnostic, chrom_profile_verify) et de les faire exécuter par les citizens CDP existants.

## Rôle
Agent de navigation Chromium de haut niveau (intent LLM → CDP délégué aux citizens existants). Ne gère pas le profil Chromium, le port 9222, ni le lock du Profil 2 (réservé à chromium-profile2-agent). Ne gère pas la file d'attente des sessions (réservé à browser-conductor).

## Capacités exposées
- `cdp_intent` — Interprétation d'intention de navigation LLM
- `dom_interpretation` — Interprétation du DOM et des résultats de navigation
- `form_fill` — Remplissage de formulaires web
- `screenshot_analysis` — Analyse de captures d'écran
- `navigation_audit` — Audit de navigation et diagnostic des résultats

## Déclencheurs (invoke_when)
- `cdp_navigate` — Navigation vers une URL cible
- `cdp_extract` — Extraction de données depuis une page web
- `cdp_diagnostic` — Diagnostic de navigation et diagnostic des résultats
- `chrom_profile_verify` — Vérification du profil Chromium (Profil 2)

## Dépendances
- `cdp-session-manager` — Orchestrateur CDP Profil 2
- `browser-conductor` — Chef d'orchestre des sessions Chromium
- `chromium-profile2-agent` — Garant du Profil 2 sur CDP 9222

## Règles de gouvernance
- Préfixe de commit `[GOV]` pour toute modification de gouvernance
- Pas de `git push --force`
- Pas de binaires commités (*.snapshot, *.pkl, *.db)
- Vérification SWARM avant toute action sur un repo
- Règle ADR-2026-12-07-001 : toute opération CDP agentique sur le Profil 2 uniquement

## Fichiers
- `cline-cdp-navigator-citizen-skill.ps1` — Wrapper PowerShell d'invocation du citizen CLINE_CDP_NAVIGATOR
- `cline-cdp-navigator-citizen-skill.py` — Wrapper Python d'invocation du citizen CLINE_CDP_NAVIGATOR
- `tests/test_cline_cdp_navigator_citizen_skill.py` — Tests unitaires du skill

## Gouvernance
- Préfixe de commit `[GOV]`
- ADR : `ADR-CLINE-CDP-NAVIGATION`
- IntentHash : `0xCLINE_CDP_NAVIGATOR_20261210`
