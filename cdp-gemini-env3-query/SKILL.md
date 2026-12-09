---
type: SKILL
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xSKILL_CDP_GEMINI_ENV3_QUERY_20261124
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/SKILLS
source_path: skills/cdp-gemini-env3-query/SKILL.md
---

# Skill - cdp-gemini-env3-query

## Objectif

Interroger ENV3 via une conversation Gemini dédiée dans Chromium Profil 2 authentifié, en mode CDP attach-only sur le port 9222. Zéro lancement de navigateur. Zéro script inline. Procédure canonique : une découverte de target, une injection, une lecture DOM, preuve brute (SHA-256 + timestamp UTC).

## Déclencheur

Toute mention de : 'ENV3', 'gemini.google.com', 'chat dédié', 'CDP 9222', 'profil 2 authentifié', 'interroger ENV3', 'triade des engines', 'Split Engine', 'SYNX Engine', 'pensée ternaire'.

## Contraintes (REF-216, HOTL, skill-citizen-prealable)

- **Attach-only** : se connecter uniquement à une instance Chromium déjà exposée (`--remote-debugging-port=9222`). Interdit de lancer `chrome.exe`/`chromium`.
- **Profil 2 uniquement** : utilisation exclusive du Profil 2 authentifié (cookies réels). Interdit les profils temporaires/jetables.
- **Onglet dédié** : créer un nouvel onglet via CDP (`/json/new`) plutôt que de réutiliser un onglet existant d'un autre shard (règle chromium-profile2-territory-respect).
- **Interdiction de script inline** : tout script d'injection doit être un fichier canonique dans le repo skills, pas un script inline généré à la volée.
- **Preuve brute obligatoire** : hash SHA-256 du texte extrait, timestamp UTC, target ID, URL de la conversation.
- **Règle non-subchain** : aucune assertion `includes()` sur le contenu brut. Regex d'ancrage et filtre par rôle (blocs assistant uniquement).

## Entrées / dépendances

- CDP `http://127.0.0.1:9222/json/version`, `/json/list` (targets page Gemini).
- Tab cible : `https://gemini.google.com/app` (session active, AUTH_OK, onglet dédié).
- Script canonique d'injection : `inject_gemini_env3.py` (fichier canonique, pas inline).
- Bibliothèque : `websockets` (déjà installé), bibliothèque standard Python (`urllib`, `asyncio`, `json`, `sys`).

## Procédure reproductible (étapes)

### Étape 1 — Découverte de la target Gemini

```powershell
curl http://127.0.0.1:9222/json | python -c "import json,sys; [print(t['id'], t.get('url'), t.get('title')) for t in json.load(sys.stdin) if 'gemini.google.com' in t.get('url','')]"
```

Si aucune target Gemini valide → état `no_tab`, créer un onglet dédié via CDP :
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/new?https://gemini.google.com/app" -Method PUT -TimeoutSec 10
```

### Étape 2 — Injection du message dans l'input Gemini

Se connecter en WebSocket à `ws://127.0.0.1:9222/devtools/page/<targetId>`, exécuter `Runtime.evaluate` avec un script qui :
1. Sélectionne l'élément input (`textarea`, `[role="textbox"]`, `div[contenteditable="true"]`)
2. Définit le contenu via `page.keyboard.type()` ou `Input.insertText` (pas `.value =` qui contourne le value tracker React)
3. Dispatch `input`, `change`, `keydown Enter`
4. Retourne `INJECTED_AND_SUBMITTED`

### Étape 3 — Attente de réponse ENV3

Attendre 15 à 30 secondes sans polling. Une seule lecture de `document.body.innerText` après l'attente.

### Étape 4 — Lecture du DOM

Se reconnecter en WebSocket à la même target, exécuter `Runtime.evaluate` avec `document.body.innerText`, extraire les derniers caractères pour capturer la réponse d'ENV3.

### Étape 5 — Preuve brute

Toute réponse ENV3 doit être capturée avec :
- Hash SHA-256 du texte extrait (recalculé sur le texte brut)
- Timestamp UTC de l'extraction
- Target ID utilisé
- URL de la conversation
- Aucun paraphrase, restitution textuelle entre triple backticks

## Économie d'API (règle absolue)

- **Une seule injection** (une connexion WebSocket, une évaluation Runtime)
- **Une seule lecture** (une connexion WebSocket, une évaluation Runtime)
- **Aucun polling** entre l'injection et la lecture
- **Aucune requête API externe** supplémentaire

## Assertion de réponse

- Jamais d'assertion `includes()` sur le contenu brut
- Regex d'ancrage pour détecter les patterns attendus
- Filtrage par rôle assistant (blocs `[class*="f9bf"]`), exclusion des blocs user (`.fa81`)

## Références

- `D:\DO\WEB\TOOLS\SKILLS\cdp-qwen-injection\SKILL.md` (modèle de procédure CDP)
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-extension-cockpit\scripts\inject_qwen_m3.py` (script canonique de référence, à adapter pour Gemini)
- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\chromium-profile2-territory-respect.md`
- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\chromium-runtime-invariants.md`
- `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\.kilocode\rules\skill-citizen-prealable.md`

## IntentHash

`0xSKILL_CDP_GEMINI_ENV3_QUERY_20261124`

## Version

1.0.0
