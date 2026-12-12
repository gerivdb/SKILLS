---
type: M3-TREE-ADR
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xM3_TREE_ADR_SKILL_CDP_EXT_PROXY_V2_SEND_WEBSOCKET_20261124
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
timestamp: "2026-11-24T03:55:00Z"
wal_reference: "WAL-0x243-M3-TREE-ADR-SKILL-CDP-EXT-PROXY-V2-SEND-WEBSOCKET-001"
invariants:
  friction: 0.0
  entropy: 0.0
---

# M3-TREE-ADR — skill cdp-ext-proxy-v2-send-websocket

## NIVEAU 1 — Dépendances inter-dépôts
- Dépend de : GOVERNANCE-HUB (règles de gouvernance, ADR, M3-BRANCH central)
- Dépend de : SKILLS (répertoire parent contenant le skill)
- Dépend de : extension chromium-proxy-v2 (implémentation cible)

## NIVEAU 2 — Dépendances déclarées
- GOVERNANCE-HUB → gouvernance, règles M3 TREE, no-cycle
- SKILLS → conteneur du skill, catalog skills.index.yaml
- chromium-proxy-v2 → extension cible (manifest v3, WebSocket localhost:8796)

## NIVEAU 3 — Services externes
- ws://localhost:8796 (serveur WebSocket local ENV2)
- https://gemini.google.com (cible d'injection DOM Gemini)

## Vérification de cycle
- Algorithme : DFS itératif
- Cycle détecté : NON
- Graphe : cdp-ext-proxy-v2-send-websocket → GOVERNANCE-HUB, SKILLS, chromium-proxy-v2

## Preuve d'absence de cycle
- Hash SHA-256 du graphe : 118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Contrat de sortie
[NO_CYCLE_CHECK] depot=cdp-ext-proxy-v2-send-websocket strate=L4-TOOLS dependances=[GOVERNANCE-HUB, SKILLS, chromium-proxy-v2, ws://localhost:8796] cycle_detecte=NON algo=DFS wal_hash=118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Référence
- **Skill** : D:\DO\WEB\TOOLS\SKILLS\cdp-ext-proxy-v2-send-websocket\SKILL.md
- **Extension** : D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo\chromium-proxy-v2\
