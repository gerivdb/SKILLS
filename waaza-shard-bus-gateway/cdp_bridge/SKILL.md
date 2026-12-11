# M3 Skill — Worker asynchrone pont WAZAA ↔ CDP (Shard Manager Supérieur ENV2)
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: L4-TOOLS | Type: SKILL | Version: 1.0
IntentHash: 0xWAZA_CDP_BRIDGE_WORKER_20261202

## Définition
Worker asynchrone qui fait le pont entre le bus WAZAA (événements `shard.{playground}`) et les conversations CDP (Gemini, DeepSeek, QWEN, Cline/VS Code sur Profil 2, port 9222). Lorsqu'un événement shard arrive sur WAZAA, le worker :
1. Se rattache à l'onglet CDP du playground cible
2. Envoie le contenu du shard via CDP (injection de message dans le DOM)
3. Attend la réponse de l'IA via CDP (surveillance du DOM)
4. Republie la réponse sur WAZAA (kilo.session.open / kilo.session.close / kilo.context.transfer)

Conforme au cycle P1→P7 d'auto-dev (P2 — Critique via conversation LLM).
Conforme au format de topic WAZAA : `{strate}/{repo}/{event}`.

## Prérequis
- Chromium lancé avec `--remote-debugging-port=9222 --remote-allow-origins=*` sur ENV2 (Profil 2)
- Port 9222 en écoute sur 127.0.0.1
- Module `websockets` installé
- Onglet du playground cible ouvert dans le Profil 2

## Contrat JSON d'entrée (événement shard WAZAA)
```json
{
  "playground": "gemini|deepseek|qwen|cline",
  "session_id": "...",
  "short_id": "...",
  "title": "...",
  "url": "...",
  "last_message_text": "...",
  "last_message_hash_sha256": "...",
  "status": "active|closed",
  "utc_extraction": "...",
  "causal_epoch": 1,
  "source_topic": "L4-TOOLS/SKILLS/shard.gemini"
}
```

## Contrat JSON de sortie (résultat du worker)
```json
{
  "shard_id": "...",
  "playground": "gemini|deepseek|qwen|cline",
  "short_id": "...",
  "status": "completed|warning|error",
  "utc_start": "...",
  "utc_end": "...",
  "cdp_injected": true|false,
  "cdp_response": "...texte de la réponse IA...",
  "response_hash_sha256": "...",
  "wazaa_republished": true|false,
  "error": null|"message d'erreur"
}
```

## Gestes (séquence atomique, une passe)

### GESTE-1 — Vérifier le port CDP
```
Invoke-RestMethod -Uri "http://127.0.0.1:9222/json/version" -TimeoutSec 3
```

### GESTE-2 — Trouver l'onglet du playground cible
Lister les onglets via `http://127.0.0.1:9222/json/list` et filtrer par playground (gemini, deepseek, qwen, cline).

### GESTE-3 — Se rattacher au WebSocket CDP de l'onglet
CDP `Runtime.enable` sur `ws://127.0.0.1:9222/devtools/page/<tab_id>`.

### GESTE-4 — Injecter le message via CDP
Tenter les sélecteurs DOM : `textarea`, `div[contenteditable='true']`, `input[type='text']`, `[class*='input']`, `[class*='prompt']`, `[class*='composer']`. Puis cliquer sur le bouton d'envoi (`button[type='submit']`, `[class*='send']`, `[aria-label*='send' i]`).

### GESTE-5 — Attendre la réponse via CDP
Surveiller le DOM pour détecter l'apparition d'un nouveau bloc de réponse (rôle assistant). Timeout 30s.

### GESTE-6 — Republier sur WAZAA
Si le bus WAZAA (wazaabus.WazaaBusCore) est disponible, publier sur `kilo.session.open` / `kilo.session.close` / `kilo.context.transfer`.

## Règles d'or
- Une seule passe par exécution (pas de boucle infinie)
- Hash SHA-256 côté Python uniquement pour les preuves d'intégrité
- Pas d'injection de message sans critère d'arrêt (timeout 30s max)
- Conforme au format de topic WAZAA : `{strate}/{repo}/{event}`
- BDCP : clapet fermé, accès exclusivement via CDP port 9222
- Mode test disponible via `--test-event` pour test unitaire sans bus WAZAA

## Fichiers associés
| Fichier | Chemin absolu |
|---------|--------------|
| Worker CDP-WAZAA | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\cdp_bridge\waaza_cdp_bridge_worker.py` |
| Passerelle WAZAA | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\waaza_shard_bus_gateway.py` |
| Bus WAZAA (référence) | `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src\bus\wazaabus.py` |

## Hash de ce skill
Horodatage: 2026-12-02T03:50:00Z | WAL: 0x243 | IntentHash: 0xWAZA_CDP_BRIDGE_WORKER_20261202
