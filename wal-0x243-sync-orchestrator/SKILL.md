---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_WAL_0x243_SYNC_ORCHESTRATOR_20261201
status: active
name: wal-0x243-sync-orchestrator
description: "Orchestrateur de synchronisation WAL 0x243 bidirectionnelle (Extension → KEEP-X Core ↔ CLAW-X). Gère le flux complet : walWrite local → sync_wal_0x243 → POST /wal → SQLite idempotent → requêtage unifié."
location: "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\wal-0x243-sync-orchestrator\scripts\wal_sync.py"
adr_ref: "ADR-2026-12-01-003-WAL-0x243-SYNC"
intent_hash_adr: "0xADR_WAL_0x243_SYNC_20261201"
keep_x_core_url: "http://127.0.0.1:8822"
wal_version: "0x243"
untracked: false
---

# SKILL — WAL 0x243 Sync Orchestrator

## Objectif

Industrialise la synchronisation bidirectionnelle des entrées **WAL 0x243** entre :
1. **Sources** : Sidekeep-X (chrome.storage.local), CLAW-X (IndexedDB clawx_memory), autres extensions
2. **Core** : KEEP-X Core (SQLite, port 8822, ThreadingHTTPServer)
3. **Consommateurs** : CLAW-X Daemon CDP, NotebookLM, outils d'analyse

## Flux synchronisé

```
┌─────────────┐     walWrite()      ┌──────────────────┐     sync_wal_0x243()      ┌─────────────────┐
│  Extension  │ ──────────────────→ │  Local Storage   │ ────────────────────────→ │  KEEP-X Core    │
│  (Keep,     │                     │  (chrome.storage │     POST /wal (idempotent)│  (SQLite,       │
│   Gemini,   │                     │   .local /        │                           │   ThreadedHTTP) │
│   DeepSeek) │                     │   IndexedDB)      │                           └────────┬────────┘
└─────────────┘                     └──────────────────┘                                    │
                                                                                              │
                                                ┌─────────────────────────────────────────────┘
                                                │ GET /wal (query)
                                                ▼
                                         ┌─────────────────┐
                                         │  Consommateurs  │
                                         │  (CLAW-X CDP,   │
                                         │   NotebookLM,   │
                                         │   Analytics)    │
                                         └─────────────────┘
```

## Format WAL 0x243 (JSON Schema)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["hash", "provider", "type", "text", "url", "timestamp_utc"],
  "properties": {
    "hash": { "type": "string", "pattern": "^[a-f0-9]{64}$" },
    "provider": { "type": "string", "enum": ["keep", "gemini", "deepseek", "qwen"] },
    "type": { "type": "string", "enum": ["prompt", "response", "system"] },
    "text": { "type": "string", "maxLength": 100000 },
    "url": { "type": "string", "format": "uri" },
    "timestamp_utc": { "type": "string", "format": "date-time" },
    "conversation_id": { "type": "string" },
    "metadata": { "type": "object" }
  }
}
```

## Endpoints KEEP-X Core

| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/health` | Health check |
| POST | `/wal` | Archiver entrée WAL (idempotent via INSERT OR IGNORE) |
| GET | `/wal` | Lister entrées (filtres: provider, type, limit, since) |
| GET | `/wal/:hash` | Récupérer par hash |

## CLI

```bash
# Sync depuis extension locale → KEEP-X Core
python scripts/wal_sync.py sync --source sidekeep-x --target keep-x-core

# Sync depuis CLAW-X IndexedDB → KEEP-X Core
python scripts/wal_sync.py sync --source clawx-memory --target keep-x-core

# Requêter entrées
python scripts/wal_sync.py query --provider keep --limit 50

# Health check
python scripts/wal_sync.py health

# Vérifier idempotence (re-send same hash)
python scripts/wal_sync.py test-idempotence --hash "abc123..."
```

## API Python

```python
from wal_sync import WalSyncOrchestrator, WalEntry

orchestrator = WalSyncOrchestrator(core_url="http://127.0.0.1:8822")

# Créer entrée
entry = WalEntry(
    hash=sha256(text),
    provider="keep",
    type="response",
    text="Contenu note",
    url="https://keep.google.com/#note/abc",
    timestamp_utc=datetime.now(timezone.utc).isoformat()
)

# Sync (POST /wal avec retry + idempotence)
result = orchestrator.push_entry(entry)
# result: {"accepted": true, "received_utc": "...", "duplicate": false}

# Batch sync
results = orchestrator.push_batch(entries)

# Query
entries = orchestrator.query(provider="keep", limit=100, since="2026-12-01T00:00:00Z")

# Export pour NotebookLM
export = orchestrator.export_notebooklm(provider="keep")
```

## Idempotence garantie

- **Côté Core** : `INSERT OR IGNORE` + index UNIQUE sur `entry_hash`
- **Côté Client** : Déduplication par hash avant envoi
- **Résultat** : Re-send même hash → HTTP 202 "accepted" + `duplicate: true`

## Retry & Resilience

| Scénario | Comportement |
|----------|--------------|
| Core down | Exponential backoff (1s, 2s, 4s, max 30s), max 5 retries |
| HTTP 4xx | Log error, no retry (payload invalide) |
| HTTP 5xx | Retry avec backoff, circuit breaker après 3 échecs |
| Timeout | Retry, puis stockage local différé (retry queue) |

## IntentHash

**0xSKILL_WAL_0x243_SYNC_ORCHESTRATOR_20261201**

## ADR de référence

- **ADR-2026-12-01-003-WAL-0x243-SYNC** (protocole complet)
- **ADR-2026-12-01-001-KEEP-CLAWX-HARMONIZATION** (architecture globale)
- **ADR-043-EXTENSION-VERSIONING-4-DECIMALS** (versionning extensions)