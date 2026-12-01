---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_KEEP_X_CORE_CDP_CLIENT_20261201
status: active
name: keep-x-core-cdp-client
description: "Client HTTP REST pour KEEP-X Core (localhost:8822). Claws : wal_post, health_check, query_wal_sqlite. Format WAL 0x243 (SHA-256, UTC, provider=keep)."
location: "D:\DO\WEB\TOOLS\L2-PLATFORM\KEEP-X\src\keep-x-core.py"
corridor_target: "bae6bd6aab4e9ecf#clawx-keep-kilo1"
corridor_logic: "bae6bd6aab4e9ecf"
instance_version: "Kilo_v1.0.1.1"
worktree: "feat/clawx-dombridge-integration"
targets: ["keep-x-core"]
claws: ["wal_post", "health_check", "query_wal_sqlite"]
untracked: false
---

# SKILL — Client CDP → KEEP-X Core (localhost:8822)

## Objectif

Client HTTP REST minimal pour interagir avec le daemon KEEP-X Core (Python, port 8822) depuis les scripts CDP / skills CLAW-X. Permet l'archivage WAL 0x243, le health check, et la requête SQLite.

## KEEP-X Core — API existante

| Méthode | Route | Description | Payload / Réponse |
|---------|-------|-------------|-------------------|
| GET | `/health` | Health check daemon | `{"status": "ok", "service": "keep-x-core"}` |
| POST | `/wal` | Réception entrée WAL 0x243 | Input: JSON WAL 0x243 → Output: `{"status": "accepted", "received_utc": "..."}` |

## Format WAL 0x243 (Entrée)

```json
{
  "hash": "sha256_hex_string_64_chars",
  "provider": "keep",
  "type": "response",
  "text": "Contenu de la note",
  "url": "https://keep.google.com/u/0/#note/abc123",
  "timestamp_utc": "2026-12-01T03:15:00.000Z"
}
```

Champs obligatoires : `hash`, `provider`, `type`, `text`, `url`, `timestamp_utc`.

## Claws disponibles

| Claw | Fonction | Implémentation |
|------|----------|----------------|
| `wal_post` | POST une entrée WAL 0x243 vers KEEP-X Core | `fetch('http://127.0.0.1:8822/wal', {method: 'POST', body: JSON.stringify(entry)})` |
| `health_check` | GET /health pour vérifier disponibilité | `fetch('http://127.0.0.1:8822/health')` |
| `query_wal_sqlite` | Requête directe SQLite (futur — nécessite endpoint GET /wal ou /query) | Non implémenté côté Core — à ajouter si besoin |

## Utilisation depuis CLAW-X / Sidekeep-X

### Depuis clawer_bridge.js (Sidekeep-X)
```javascript
async postWALToCore(entries) {
  for (const entry of entries) {
    const payload = { hash: entry.hash, provider: 'keep', type: 'response', text: entry.text, url: entry.url, timestamp_utc: entry.timestamp };
    await fetch('http://127.0.0.1:8822/wal', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
  }
}
```

### Depuis cdp_gateway_kilo.py (Daemon CDP)
```python
import urllib.request, json

def wal_post(entry: dict) -> tuple[int, str]:
    data = json.dumps(entry).encode()
    req = urllib.request.Request('http://127.0.0.1:8822/wal', data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
```

## Corridor d'isolation

- **Corridor** : `#clawx-keep-kilo1` (partagé avec content_keep.js et clawer-x-sidekeep-bridge)
- **Logique partagée** : `bae6bd6aab4e9ecf`
- **Note** : Ce skill ne fait pas de CDP direct — c'est un client HTTP local. Le corridor s'applique aux skills appelants.

## Dépendances

- **KEEP-X Core daemon** actif : `python src/keep-x-core.py` (port 8822)
- **SQLite** : `D:\DO\WEB\TOOLS\L2-PLATFORM\KEEP-X\keep_x.db` (table `wal_entries`)
- **IntentHash KEEP-X Core** : `0xKEEP_X_CORE_20261128`
- **Citizen DAX** : `keep-x-core` (actif)

## IntentHash

**0xSKILL_KEEP_X_CORE_CDP_CLIENT_20261201**

## ADR de référence

- **ADR** : ADR-043-EXTENSION-VERSIONING-4-DECIMALS
- **ADR requis** : ADR-XXX-WAL-0x243-SYNC (protocole sync bidirectionnel), ADR-XXX-KEEP-CLAWX-HARMONIZATION