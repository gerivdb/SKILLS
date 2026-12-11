# M3 Skill — Extractor shard Gemini via CDP (Profil 2)
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: ENV2 | Type: SKILL | Version: 1.0
IntentHash: 0xCDP_GEMINI_SHARD_ADAPTER_20261201

## Définition
Primitive de compétence atomique pour extraire, en une seule passe CDP, les métadonnées normalisées d'une conversation Gemini (Profil 2 authentifié, port 9222) au format Shard Manager Supérieur du métacluster ENV2. Lecture seule : aucune injection de message.

## Prérequis
- Chromium lancé avec --remote-debugging-port=9222 --remote-allow-origins=* sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Onglet Gemini ouvert dans le Profil 2
- Python avec module websockets installé sur ENV2

## Sélecteurs DOM valides (preuve CDP)

| Élément | Sélecteur CSS | Statut |
|---------|--------------|--------|
| Réponse Gemini | `div.response-content` | ✅ Valide (skill m3-cdp-gemini-dialog) |
| Réponse Gemini (alt) | `div.markdown.markdown-main-panel` | ✅ Valide (skill m3-cdp-gemini-dialog) |
| Titre de page | `h1` | ✅ Valide (DOM standard) |

## Gestes (séquence atomique, une passe)

### GESTE-1 — Vérifier le port CDP
```
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 3
```
Résultat attendu : JSON avec `webSocketDebuggerUrl`.

### GESTE-2 — Lister les onglets et trouver Gemini
```
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/list" -TimeoutSec 5
```
Filtrer : `title` contient "Gemini" ou `url` contient `gemini.google.com`. Extraire : `id`.

### GESTE-3 — Se rattacher au WebSocket CDP de l'onglet
CDP `Runtime.enable` sur `ws://127.0.0.1:9222/devtools/page/<tab_id>`.

### GESTE-4 — Extraire titre, URL et dernier message
- Titre via DOM `h1` (fallback titre d'onglet CDP).
- Dernier message assistant via `div.response-content` / `div.markdown.markdown-main-panel`.
- Calcul du hash SHA-256 sur `last_message_text` (côté Python).

### GESTE-5 — Émettre le JSON normalisé
```json
{
  "playground": "gemini",
  "session_id": "<tab_id>",
  "short_id": "<tab_id[:12]>",
  "title": "<titre>",
  "url": "<url_onglet>",
  "last_message_text": "<texte>",
  "last_message_hash_sha256": "<hash_sha256>",
  "status": "active|closed",
  "utc_extraction": "<ISO-8601 UTC>"
}
```

## Règles d'or
- Une seule passe par exécution (pas de boucle infinie, pas de polling bloquant).
- DOM Empiricism : sélecteurs validés par CDP uniquement.
- Verbatim Fidelity : restitution textuelle + hash SHA-256 pour preuve d'intégrité.
- Pas d'injection de message sans critère d'arrêt (ce skill est en lecture seule).
- BDCP : clapet fermé, accès exclusivement via CDP port 9222.

## Preuve d'exécution (cette session)
- Date/heure : 2026-12-01T00:42:00Z
- Fichier : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-gemini-shard-adapter\extract_gemini_shard.py`
- Syntaxe Python : OK (`py_compile`)
- SHA-256 : OK (`9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08` pour "test")
- Commit : `37cdda7` [HOTL-STEP] feat(cdp-gemini-shard-adapter): etape 1

## Fichiers associés sur disque
| Fichier | Chemin absolu |
|---------|--------------|
| Extracteur shard Gemini | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cdp-gemini-shard-adapter\extract_gemini_shard.py` |
| Skill CDP référence | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\m3-cdp-gemini-dialog\gemini_cdp_dialog.py` |
| Lanceur Profil 2 | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\chromium-extension-cockpit\scripts\launch_profile2.ps1` |

## Hash de ce skill
Horodatage: 2026-12-01T00:42:00Z | WAL: 0x243 | IntentHash: 0xCDP_GEMINI_SHARD_ADAPTER_20261201
