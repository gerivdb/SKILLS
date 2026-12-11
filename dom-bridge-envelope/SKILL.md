---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-01"
intent_hash: 0xDOM_BRIDGE_ENVELOPE_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/dom-bridge-envelope/SKILL.md
path: dom-bridge-envelope
name: dom-bridge-envelope
description: "Enveloppe de message typée (pass_id, corridor, utc, sha256) + garde-fou EchoGuard anti-boucle d'écho pour le pont CLAW-X v2.0.0 ↔ Proxy Synaptique DOM Bridge (chromium-dom-bridge). Contrat de non-pollution conversationnelle."
trigger: dom_bridge_envelope
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: dom-bridge-envelope-001
timestamp: "2026-12-01T02:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-DOM-BRIDGE-ENVELOPE-001"
---

# dom-bridge-envelope

## Objectif

Définir l'enveloppe de message typée et le garde-fou anti-boucle d'écho (EchoGuard) pour les échanges entre CLAW-X v2.0.0 et le Proxy Synaptique DOM Bridge (chromium-dom-bridge) via CDP port 127.0.0.1:9222 (Profil 2, ENV2).

L'enveloppe impose :
- Un identifiant de passe unique (`pass_id`) pour chaque message
- Un identifiant de corridor (`corridor`) pour la traçabilité métadonnées
- Un horodatage UTC (`utc`) à la seconde
- Un hash SHA-256 (`sha256`) du payload + utc pour intégrité
- Un garde-fou anti-boucle d'écho (`EchoGuard`) bloquant la réinjection d'un `pass_id` déjà traité (TTL configurable)

## Déclencheur

`dom_bridge_envelope` — toute création ou validation d'enveloppe de message typée pour le pont CDP ↔ DOM Bridge.

## Prérequis

- Python 3.x avec module `hashlib`, `uuid`, `dataclasses`
- Fichier `dom_bridge_envelope.py` présent dans `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\`

## Format d'enveloppe

```json
{
  "envelope_version": "1.0",
  "pass_id": "<uuid-like 16 hex chars>",
  "corridor": "bae6bd6aab4e9ecf",
  "utc": "2026-12-01T02:40:00Z",
  "action": "INJECT_PROMPT|QUERY_STATE|EXTRACT_RESPONSE|ACK",
  "payload": {...},
  "sha256": "<hash du payload + utc>",
  "source": "claw-x|dom-bridge",
  "target": "dom-bridge|claw-x"
}
```

## Garde-fou EchoGuard

- Registre en mémoire des `pass_id` déjà vus
- TTL configurable (défaut 300 secondes)
- Bloque la réinjection d'un message déjà traité sur le même corridor
- Nettoyage automatique des entrées expirées

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dom-bridge-envelope/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\dom_bridge_envelope.py` |
