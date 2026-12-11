# M3 Skill — Extractor shard DeepSeek via CDP (storage.local)
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xCDP_DEEPSEEK_SHARD_ADAPTER_20261201

## Définition
Primitive de compétence atomique pour extraire, en une seule passe CDP, les métadonnées normalisées d'une conversation DeepSeek (Profil 2 authentifié, port 9222) en lisant chrome.storage.local (clé deepseekSessionList) au format Shard Manager Supérieur du métacluster ENV2. Lecture seule : aucune injection de message.

## Prérequis
- Chromium lancé avec --remote-debugging-port=9222 --remote-allow-origins=* sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Onglet chat.deepseek.com ouvert dans le Profil 2
- Python avec module websockets installé sur ENV2
- Clé localStorage `deepseekSessionList` présente côté page DeepSeek

## Sélecteurs / stockage valides (preuve CDP à confirmer sur ENV2)

| Élément | Source | Statut |
|---------|--------|--------|
| Liste des sessions | `localStorage.deepseekSessionList` (JSON) | À valider par CDP sur chat.deepseek.com |
| ID de session | `last.id` / `last.sessionId` | À valider |
| Titre de session | `last.title` / `last.name` | À valider |
| Dernier message | `last.lastMessage` / `last.content` / `last.text` | À valider |

## Gestes (séquence atomique, une passe)

### GESTE-1 — Vérifier le port CDP
```
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 3
```

### GESTE-2 — Lister les onglets et trouver DeepSeek
```
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/list" -TimeoutSec 5
```
Filtrer : `url` contient `chat.deepseek.com` ou `title` contient "DeepSeek". Extraire : `id`.

### GESTE-3 — Se rattacher au WebSocket CDP de l'onglet
CDP `Runtime.enable` sur `ws://127.0.0.1:9222/devtools/page/<tab_id>`.

### GESTE-4 — Lire chrome.storage.local (clé deepseekSessionList)
Évaluation JS côté page :
```javascript
localStorage.getItem('deepseekSessionList')
```
Parser le JSON, prendre le dernier élément de la liste, extraire id/title/lastMessage/url.

### GESTE-5 — Émettre le JSON normalisé
```json
{
  "playground": "deepseek",
  "session_id": "<id_session_ou_tab_id>",
  "short_id": "<session_id[:12]>",
  "title": "<titre_session>",
  "url": "<url_session_ou_onglet>",
  "last_message_text": "<dernier_message>",
  "last_message_hash_sha256": "<hash_sha256>",
  "status": "active|closed",
  "utc_extraction": "<ISO-8601 UTC>"
}
```

## Règles d'or
- Une seule passe par exécution (pas de boucle infinie, pas de polling bloquant).
- DOM Empiricism : le sélecteur de stockage `deepseekSessionList` doit être confirmé par CDP avant utilisation en production.
- Verbatim Fidelity : restitution textuelle + hash SHA-256 pour preuve d'intégrité.
- Pas d'injection de message sans critère d'arrêt (ce skill est en lecture seule).
- BDCP : clapet fermé, accès exclusivement via CDP port 9222.

## Preuve d'exécution (cette session)
- Date/heure : 2026-12-01T00:44:00Z
- Fichier : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-deepseek-shard-adapter\extract_deepseek_shard.py`
- Syntaxe Python : OK (`py_compile`)
- SHA-256 : OK (`6f7ac1823da81d2e52d1a1549ee69c85bbf8bb56d06682849e7c09da2785ce3b` pour "deepseek")
- Commit .py : `3565614` [HOTL-STEP] feat(cdp-deepseek-shard-adapter): etape 1

## Fichiers associés sur disque
| Fichier | Chemin absolu |
|---------|--------------|
| Extracteur shard DeepSeek | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-deepseek-shard-adapter\extract_deepseek_shard.py` |
| Skill CDP référence (Gemini) | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-cdp-gemini-dialog\gemini_cdp_dialog.py` |
| Lanceur Profil 2 | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-extension-cockpit\scripts\launch_profile2.ps1` |

## Hash de ce skill
Horodatage: 2026-12-01T00:44:00Z | WAL: 0x243 | IntentHash: 0xCDP_DEEPSEEK_SHARD_ADAPTER_20261201
