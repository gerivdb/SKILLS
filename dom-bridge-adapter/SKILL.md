---
type: SKILL
version: 1.0.0
status: active
date: "2026-12-01"
intent_hash: 0xDOM_BRIDGE_ADAPTER_20261201
layer: L4-TOOLS
author: gerivdb
source_repo: gerivdb/L4-TOOLS
source_path: SKILLS/dom-bridge-adapter/SKILL.md
path: dom-bridge-adapter
name: dom-bridge-adapter
description: "Adaptateur CDP vers DOM Bridge pour cdp_gateway_kilo.py (Axe 6 CLAW-X v2.0.0). Injection de prompt via window.postMessage, lecture d'état via window.__bridgeState et DOMBridgeAPI, extraction DOM stabilisée, acquittement de message (anti-boucle). Contrat de non-pollution avec garde-fou pré-envoi et en-tête d'identité."
trigger: dom_bridge_adapter
anti_triggers: []
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: H
turn_counter: 1
uuid: dom-bridge-adapter-001
timestamp: "2026-12-01T02:40:00Z"
invariants:
  friction: 0.0
  entropy: 0.0
  wal_reference: "WAL-0x244-DOM-BRIDGE-ADAPTER-001"
---

# dom-bridge-adapter

## Objectif

Permettre à `cdp_gateway_kilo.py` de communiquer avec le Proxy Synaptique DOM Bridge (chromium-dom-bridge) via :
- L'enveloppe de message typée (`dom_bridge_envelope.Envelope`)
- Le garde-fou anti-boucle d'écho (`dom_bridge_envelope.EchoGuard`)
- L'injection de prompts via `window.postMessage` (source: `dom-bridge-external`)
- La lecture de l'état via `window.__bridgeState` et `window.DOMBridgeAPI`

## Déclencheur

`dom_bridge_adapter` — toute action de pont CDP ↔ DOM Bridge (injection, état, extraction, acquittement).

## Prérequis

- Port CDP 127.0.0.1:9222 accessible (Profil 2, ENV2)
- Onglet Gemini contenant le fragment `#clawx-dombridge-kilo2` (instance Kilo shard H)
- Fichiers `dom_bridge_envelope.py` et `dom_bridge_adapter.py` présents

## Actions exposées

| Action | Description |
|--------|-------------|
| `claw_status_dom_bridge` | Interroge l'état du pont DOM Bridge |
| `claw_inject_dom_bridge` | Injecte un prompt via le DOM Bridge avec anti-boucle |
| `claw_extract_dom_bridge` | Extrait la réponse DOM stabilisée via le DOM Bridge |
| `claw_ack_dom_bridge` | Acquitte un message reçu (anti-boucle) |
| `dom_bridge_stats` | Statistiques du garde-fou anti-boucle d'écho |

## Contrat de non-pollution

- Garde-fou pré-envoi obligatoire : vérifie le fragment dédié `#clawx-dombridge-kilo2` avant tout envoi
- En-tête d'identité explicite : `INSTANCE=shard_H FRAGMENT=#clawx-dombridge-kilo2 CORRIDOR_LOGIC=bae6bd6aab4e9ecf`
- Zéro injection croisée : interdiction formelle d'injecter sur le fragment d'une autre instance
- Rejet explicite : `exit_code != 0` si le fragment est absent ou altéré

## Fichiers associés

| Fichier | Chemin absolu |
|---------|--------------|
| Skill | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dom-bridge-adapter/SKILL.md` |
| Script | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chrome-ext-clawx\dom_bridge_adapter.py` |
