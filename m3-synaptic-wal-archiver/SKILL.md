---
type: SKILL
version: "1.0.0"
status: active
intent_hash: 0xSKILL_M3_WAL_ARCHIVER_20261128
shard_id: "G"
turn_counter: "1"
timestamp: "2026-11-28T06:00:00Z"
wal_reference: "0x243"
stratum: "L4-TOOLS"
invariants:
  friction: 0.0
  entropy: 0.0
---

# Skill : m3-synaptic-wal-archiver — Archivation WAL 0x243 pour extensions M3

## Déclencheur
Toute opération d'archivation de preuve WAL (hash SHA-256, timestamp UTC, provider, texte, statut) depuis une extension M3 (DEEP-X, GEM-X, Sidekeep-X, QWX) vers la base de données DAX (`skills_database.db`, table `proofs`).

## Protocole

### Étape 1 — Vérifier que DAX est accessible
Vérifier que le fichier `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` existe et que la table `proofs` est accessible.

### Étape 2 — Archiver une réponse
Utiliser `wal_archiver.archive_entry()` pour archiver une réponse :
```python
from quantx.wal_archiver import archive_entry

row_id = archive_entry(
    provider="deepseek",
    hash_value="<sha-256>",
    text="<texte de la réponse>",
    is_complete=True,
    message_count=1,
    raw={"url": "https://chat.deepseek.com/", "cycle": 1}
)
```

### Étape 3 — Archiver un résultat d'agrégation
Utiliser `wal_archiver.archive_aggregation_result()` pour archiver toutes les réponses d'un `AggregationResult` :
```python
from quantx.wal_archiver import archive_aggregation_result

inserted_ids = archive_aggregation_result(result)
```

### Étape 4 — Vérifier l'archivation
Requêter la table `proofs` dans `skills_database.db` pour vérifier que l'entrée WAL 0x243 a été créée avec le hash SHA-256 et le timestamp UTC.

## Dépendances
- `quantx-engine` (modèle de données `AggregationResult`, `BridgeResponse`)
- `quantx-bridge-aggregator` (agrégation des contrats SynapticBridge)
- `DAX` (base de données SQLite `skills_database.db`)

## Référence ADR
- **ADR** : Charte du Pôle Web (`D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\docs\CHARTE-POLE-WEB-EXTENSIONS.md`)
- **IntentHash** : `0xSKILL_M3_WAL_ARCHIVER_20261128`
- **Dépôt** : gerivdb/QUANTX (L2-PLATFORM)
- **Fichier source** : `D:\DO\WEB\TOOLS\L2-PLATFORM\QUANTX\src\wal_archiver.py`
