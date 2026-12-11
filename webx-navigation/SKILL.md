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

## Accès CDP natif — port 9222 (vrai profil 2 authentifié)
Le port `127.0.0.1:9222` est un **serveur CDP natif** (HTTP + WebSocket). Il n'a **pas besoin de Playwright** pour être interrogé. Une instance Chromium avec le vrai profil 2 authentifié peut y écouter en permanence.

### Procédure d'accès sans Playwright
1. Lister les targets CDP : `curl http://127.0.0.1:9222/json` ou utiliser le helper ci-dessous.
2. Se connecter en WebSocket à `ws://127.0.0.1:9222/devtools/page/<targetId>`.
3. Évaluer `Runtime.evaluate` avec `document.body.innerText` pour extraire le texte de la page.
4. Aucun cookie, aucune authentification supplémentaire requise : l'instance sur 9222 utilise déjà le vrai profil 2 avec ses cookies de session.

### Helper canonique
**Fichier** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-extension-cockpit\scripts\dump_cdp_page.py`  
**Usage** :
```powershell
# Lister les targets CDP disponibles
python dump_cdp_page.py

# Dump la target dont l'URL contient "qwen.ai" vers un fichier
python dump_cdp_page.py --url qwen.ai --output qwen_dump.md

# Afficher le texte brut sur stdout
python dump_cdp_page.py --url qwen.ai
```
**Dépendances** : `websockets` (déjà installé), bibliothèque standard Python uniquement.

### Preuve d'extraction réussie
Le dump de `https://chat.qwen.ai/c/edf26c0c-2f45-41ff-9579-283573de1b18` a été extrait via ce procédé et enregistré dans `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\qwen_conversation_dump.md` (SHA-256 : `b806d95757dd0dc3295dd5766b6d8191ac5fa86d90d0e66a71badce251a2769e`).

## Limite connue (WEBX)
WEBX crée des profils temporaires isolés. Pour accéder à un playground authentifié (ex: `https://chat.qwen.ai/c/...` sur un compte personnel) **via WEBX**, il faut un profil utilisateur chargé avec ses cookies, ce qui sort du périmètre WEBX. L'accès au vrai profil 2 se fait **directement via le CDP natif sur le port 9222**, pas via WEBX.

## IntentHash
`0xSKILL_WEBX_NAVIGATION_20261122`

## Version
1.0.1
