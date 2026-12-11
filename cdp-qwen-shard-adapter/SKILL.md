# M3 Skill — Extractor shard QWEN via CDP
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xCDP_QWEN_SHARD_ADAPTER_20261201

## Définition
Primitive de compétence atomique pour extraire, en une seule passe CDP, les métadonnées normalisées d'une conversation QWEN (Profil 2 authentifié, port 9222) au format Shard Manager Supérieur du métacluster ENV2. Lecture seule : aucune injection de message.

## Prérequis
- Chromium lancé avec --remote-debugging-port=9222 --remote-allow-origins=* sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Onglet qwen.ai ouvert dans le Profil 2
- Python avec module websockets installé sur ENV2

## Sélecteurs / stockage (A VALIDER empiriquement sur qwen.ai — rule DOM Empiricism)

| Élément | Source | Statut |
|---------|--------|--------|
| Liste des sessions | `localStorage.qwenSessionList` (JSON) | À valider par CDP |
| ID de session | `last.id` / `last.sessionId` | À valider |
| Titre de session | `last.title` / `last.name` | À valider |
| Dernier message | `last.lastMessage` / `last.content` / `last.text` | À valider |
| Fallback DOM | `.markdown, .response, [class*='message'], [class*='chat']` | À valider par CDP |

## Gestes (séquence atomique, une passe)

### GESTE-1 — Vérifier le port CDP
```
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 3
```

### GESTE-2 — Lister les onglets et trouver QWEN
```
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/list" -TimeoutSec 5
```
Filtrer : `url` contient `qwen.ai` ou `title` contient "QWEN". Extraire : `id`.

### GESTE-3 — Se rattacher au WebSocket CDP de l'onglet
CDP `Runtime.enable` sur `ws://127.0.0.1:9222/devtools/page/<tab_id>`.

### GESTE-4 — Lire le stockage local QWEN et fallback DOM
Évaluation JS : `localStorage.getItem('qwenSessionList')`. Parser le JSON, prendre le dernier élément. Si vide, lire le dernier message via les sélecteurs DOM (à valider).

### GESTE-5 — Émettre le JSON normalisé
```json
{
  "playground": "qwen",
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
- DOM Empiricism : aucun sélecteur QWEN n'est supposé valide sans preuve CDP préalable ; les sélecteurs ci-dessus sont à valider sur qwen.ai avant mise en production.
- Verbatim Fidelity : restitution textuelle + hash SHA-256 pour preuve d'intégrité.
- Pas d'injection de message sans critère d'arrêt (lecture seule).
- BDCP : clapet fermé, accès exclusivement via CDP port 9222.

## Preuve d'exécution (cette session)
- Date/heure : 2026-12-01T00:49:00Z
- Fichier : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-qwen-shard-adapter\extract_qwen_shard.py`
- Syntaxe Python : OK (`py_compile`)
- Commit groupe .py + SKILL.md : ce commit

## Fichiers associés sur disque
| Fichier | Chemin absolu |
|---------|--------------|
| Extracteur shard QWEN | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-qwen-shard-adapter\extract_qwen_shard.py` |
| Lanceur Profil 2 | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-extension-cockpit\scripts\launch_profile2.ps1` |

## Hash de ce skill
Horodatage: 2026-12-01T00:49:00Z | WAL: 0x243 | IntentHash: 0xCDP_QWEN_SHARD_ADAPTER_20261201
