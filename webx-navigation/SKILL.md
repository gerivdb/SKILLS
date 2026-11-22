# Skill: webx-navigation

## Description
Pilotage de la navigation web souveraine via WEBX (gerivdb/WEBX, strate L2-PLATFORM, couche N+1). Permet d'éviter l'amnésie sur les outils de navigation disponibles dans l'écosystème en référençant WEBX comme source de vérité unique pour les browsers, drivers, profils et sessions.

## Déclencheur
Toute mention de : 'navigateur', 'browser', 'Chromium', 'Playwright', 'CDP', 'profil', 'session web', 'WEBX', 'profil 2', 'cookies', 'authentifié', 'headless', 'Gemini', 'Qwen', 'accès externe LLM', 'contournement quota'.

## Référence globale
- **Repo skills** : `D:\DO\WEB\TOOLS\SKILLS` (gerivdb/SKILLS, versionné)
- **Repo citizens** : `D:\DO\WEB\TOOLS\L3-CITIZENS` (gerivdb/L3-CITIZENS, versionné)
- **Repo WEBX** : `D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX` (gerivdb/WEBX)

## Capacités
- Lister les drivers disponibles : `webx drivers list`
- Lister les templates de profils BDCP : `webx session start --help`
- Démarrer une session isolée : `webx session start --browser=chrome --profile=bdcp-base`
- Lister les sessions actives : `webx session list`
- Arrêter une session : `webx session stop --session-id=<id>`
- Importer la bibliothèque Python : `from webx.cluster import WebCluster`

## Doctrine BDCP (7 principes)
1. Proxy CDP obligatoire : toute navigation passe par un proxy CDP actif
2. Pas de service REST : CLI ou import Python uniquement
3. Isolation des profils : chaque session utilise un profil temporaire isolé
4. Nettoyage PID-only : l'arrêt de session ne cible que le processus parent enregistré
5. Cookie policy générique : `cookie_policy_file` dans `SOT/drivers/*.yaml`
6. MCP externe : `orchestration_layer: external` pour tous les drivers
7. Traçabilité : VALIDATION/ + PRD-MOC/ pour chaque driver et intégration

## Ce que WEBX ne fait PAS
- ❌ Ne charge PAS un profil utilisateur existant avec cookies (profil 2 authentifié)
- ❌ Ne persiste aucun cookie/token/localStorage hors `.gitignore`
- ❌ Pas de serveur MCP interne
- ❌ Pas de service REST

## Limite connue
WEBX crée des profils temporaires isolés. Pour accéder à un playground authentifié (ex: `https://chat.qwen.ai/c/...` sur un compte personnel), il faut un profil utilisateur chargé avec ses cookies, ce qui sort du périmètre WEBX et nécessite un lancement externe avec `--user-data-dir` pointant vers le profil authentifié.

## IntentHash
`0xSKILL_WEBX_NAVIGATION_20261122`

## Version
1.0.0
