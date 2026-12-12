# M3 Skill — Passerelle WAZAA unifiée shard → bus kilo.session.*
WAL: 0x243 | F = 0.0 | H = 0.0 | Strate: L4-TOOLS | Type: SKILL | Version: 1.0
IntentHash: 0xWAZA_SHARD_BUS_GATEWAY_20261201

## Définition
Passerelle WAZAA unifiée pour le Shard Manager Supérieur du métacluster ENV2. Souscrit aux événements des 4 adaptateurs shard (gemini, deepseek, qwen, cline) sur les topics `{strate}/SKILLS/shard.{playground}` et republie `kilo.session.open`, `kilo.session.close`, `kilo.context.transfer` sur le bus unifié WAZAA.

## Prérequis
- Daemon WAZAA lancé (`src/bus_runner.py`) sur `http://localhost:8200` (port 8200)
- Module `wazaabus` importable depuis `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src\bus`
- Les 4 adaptateurs shard publient sur leurs topics respectifs

## Topics WAZAA (format {strate}/{repo}/{event})

| Sens | Topic | Description |
|------|-------|-------------|
| Entrée | `L4-TOOLS/SKILLS/shard.gemini` | Événements adaptateur Gemini |
| Entrée | `L4-TOOLS/SKILLS/shard.deepseek` | Événements adaptateur DeepSeek |
| Entrée | `L4-TOOLS/SKILLS/shard.qwen` | Événements adaptateur QWEN |
| Entrée | `L4-TOOLS/SKILLS/shard.cline` | Événements adaptateur Cline/VS Code |
| Sortie | `L4-TOOLS/SKILLS/kilo.session.open` | Ouverture de session shard |
| Sortie | `L4-TOOLS/SKILLS/kilo.session.close` | Fermeture de session shard |
| Sortie | `L4-TOOLS/SKILLS/kilo.context.transfer` | Transfert de contexte entre playgrounds |

## Gestes (séquence atomique)

### GESTE-1 — Initialiser le bus WAZAA
```python
bus = WazaaBusCore()
```

### GESTE-2 — Souscrire aux 4 topics shard
```python
for playground in ("gemini", "deepseek", "qwen", "cline"):
    bus.subscribe(f"L4-TOOLS/SKILLS/shard.{playground}", handler)
```

### GESTE-3 — Traiter l'événement entrant
Extraire `playground`, `session_id`, `status`, `title`, `url`, `last_message_hash_sha256`, `utc_extraction` de la charge utile.

### GESTE-4 — Republier sur le bus unifié
- `status in (open, active)` → `kilo.session.open`
- `status == closed` → `kilo.session.close`
- `context_transfer` présent → `kilo.context.transfer`

## Règles d'or
- Conforme au format de topic WAZAA : `{strate}/{repo}/{event}`.
- Une seule passe par traitement d'événement (pas de boucle infinie).
- Pas d'injection de message vers les playgrounds (ce skill ne fait que relayer le bus).
- BDCP : accès exclusivement via le bus WAZAA local (port 8200), aucun accès réseau direct.
- Preuve matérielle : hash SHA-256 déjà calculé par les adaptateurs, préservé dans la charge utile relayée.

## Preuve d'exécution (cette session)
- Date/heure : 2026-12-01T00:46:00Z
- Fichier : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\waaza_shard_bus_gateway.py`
- Syntaxe Python : OK (`py_compile`)
- Commit .py : `eaf31ec` [HOTL-STEP] feat(waaza-shard-bus-gateway): etape 1

## Fichiers associés sur disque
| Fichier | Chemin absolu |
|---------|--------------|
| Passerelle WAZAA shard | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\waaza_shard_bus_gateway.py` |
| Bus WAZAA (reference) | `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\src\bus\wazaabus.py` |
| Publisher WAZAA ENV3 (modele) | `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\wazaa_env3_publisher.py` |
| Topics WAZAA | `D:\DO\WEB\TOOLS\L4-TOOLS\WAZAA\topics.yaml` |

## Hash de ce skill
Horodatage: 2026-12-01T00:46:00Z | WAL: 0x243 | IntentHash: 0xWAZA_SHARD_BUS_GATEWAY_20261201
