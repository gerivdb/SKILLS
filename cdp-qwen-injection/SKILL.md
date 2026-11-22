# Skill: cdp-qwen-injection

## Description
Procédure d'injection et de lecture dans une conversation Qwen authentifiée via le serveur CDP natif sur `127.0.0.1:9222`. Zéro Playwright. Une seule connexion WebSocket pour l'injection, une pour la lecture. Conforme à l'économie d'API : pas de polling, pas de requêtes répétées.

## Déclencheur
Toute mention de : 'Qwen', 'chat.qwen.ai', 'CDP 9222', 'profil 2', 'injection input', 'lecture DOM', 'injection qwen', 'cdp-qwen'.

## Référence globale
- **Repo skills** : `D:\DO\WEB\TOOLS\SKILLS` (gerivdb/SKILLS, versionné)
- **Repo citizens** : `D:\DO\WEB\TOOLS\L3-CITIZENS` (gerivdb/L3-CITIZENS, versionné)
- **Repo scripts** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-extension-cockpit` (versionné)

## Dépendance
- `websockets` (déjà installé dans l'environnement Python local)
- Bibliothèque standard Python uniquement (`urllib`, `asyncio`, `json`, `sys`)
- Serveur CDP natif actif sur `127.0.0.1:9222` (vrai profil 2 authentifié, Chromium lancé via `.vscode/launch.json` "Chromium Profil 2")

## Procédure reproductible (étapes)

### Étape 1 — Découverte de la target Qwen
```powershell
curl http://127.0.0.1:9222/json | python -c "import json,sys; [print(t['id'], t.get('url')) for t in json.load(sys.stdin) if 'qwen.ai' in t.get('url','')]"
```

### Étape 2 — Injection du message dans l'input Qwen
Se connecter en WebSocket à `ws://127.0.0.1:9222/devtools/page/<targetId>`, exécuter `Runtime.evaluate` avec un script qui :
1. Sélectionne l'élément input (textarea, [role="textbox"], input[type="text"], ou div[contenteditable])
2. Définit `input.value` avec le message
3. Dispatch `input`, `change`, `keydown Enter`
4. Retourne `INJECTED_AND_SUBMITTED`

### Étape 3 — Attente de réponse Qwen
Qwen est lent (plus que Gemini). Attendre 20 à 60 secondes sans polling. Une seule lecture de `document.body.innerText` après l'attente.

### Étape 4 — Lecture du DOM
Se reconnecter en WebSocket à la même target, exécuter `Runtime.evaluate` avec `document.body.innerText`, extraire les derniers caractères pour capturer la réponse.

## Script canonique
**Fichier** : `inject_qwen_m3.py`  
**Emplacement** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-extension-cockpit\scripts\inject_qwen_m3.py`  
**Usage** :
```powershell
python inject_qwen_m3.py
```
Le script contient le message en dur, découvre la target Qwen automatiquement, injecte, attend 20 s, lit le DOM, affiche les 5000 derniers caractères.

## Économie d'API (règle absolue)
- **Une seule injection** (une connexion WebSocket, une évaluation Runtime)
- **Une seule lecture** (une connexion WebSocket, une évaluation Runtime)
- **Aucun polling** entre l'injection et la lecture
- **Aucune requête API externe** supplémentaire

## Preuve brute
Toute réponse Qwen doit être capturée avec :
- Hash SHA-256 du texte extrait
- Timestamp UTC de l'extraction
- Target ID utilisé
- URL de la conversation

## Lien avec WEBX et GOST
- WEBX (`D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX`) : source de vérité pour les drivers et profils, mais ne charge pas de profil utilisateur existant (profils temporaires isolés)
- GOST (`D:\DO\WEB\TOOLS\L0-CANON\GOST`) : cadre d'accès furtif, reçoit le document M3 (`M3-REFLEXION-PROCEDURALE-SCENARIOS-GOST.md`) et l'ADR-001 (renommage BDCP → MODE_FURTIF)

## IntentHash
`0xSKILL_CDP_QWEN_INJECTION_20261122`

## Version
1.0.0
