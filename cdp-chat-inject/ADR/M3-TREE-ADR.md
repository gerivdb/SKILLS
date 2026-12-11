---
type: M3-TREE-ADR
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xM3_TREE_ADR_SKILL_CDP_CHAT_INJECT_20261124
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
timestamp: "2026-11-24T03:55:00Z"
wal_reference: "WAL-0x243-M3-TREE-ADR-SKILL-CDP-CHAT-INJECT-001"
invariants:
  friction: 0.0
  entropy: 0.0
---

# M3-TREE-ADR — skill cdp-chat-inject

## NIVEAU 1 — Dépendances inter-dépôts
- Dépend de : GOVERNANCE-HUB (règles de gouvernance, ADR, M3-BRANCH central)
- Dépend de : SKILLS (répertoire parent contenant le skill)

## NIVEAU 2 — Dépendances déclarées
- GOVERNANCE-HUB → gouvernance, règles M3 TREE, no-cycle
- SKILLS → conteneur du skill, catalog skills.index.yaml

## NIVEAU 3 — Services externes
- https://gemini.google.com (cible d'injection Gemini)
- https://chat.deepseek.com (cible d'injection DeepSeek)
- https://chat.qwen.ai (cible d'injection Qwen)

## Vérification de cycle
- Algorithme : DFS itératif
- Cycle détecté : NON
- Graphe : cdp-chat-inject → GOVERNANCE-HUB, SKILLS

## Preuve d'absence de cycle
- Hash SHA-256 du graphe : 118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Contrat de sortie
[NO_CYCLE_CHECK] depot=cdp-chat-inject strate=L4-TOOLS dependances=[GOVERNANCE-HUB, SKILLS] cycle_detecte=NON algo=DFS wal_hash=118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Référence
- **Skill** : D:\DO\WEB\TOOLS\SKILLS\cdp-chat-inject\SKILL.md
