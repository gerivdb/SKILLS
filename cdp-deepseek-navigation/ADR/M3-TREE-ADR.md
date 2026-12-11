---
type: M3-TREE-ADR
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xM3_TREE_ADR_SKILL_CDP_DEEPSEEK_NAVIGATION_20261124
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
timestamp: "2026-11-24T03:15:00Z"
wal_reference: "WAL-0x243-M3-TREE-ADR-SKILL-CDP-DEEPSEEK-NAVIGATION-001"
invariants:
  friction: 0.0
  entropy: 0.0
---

# M3-TREE-ADR — skill cdp-deepseek-navigation

## NIVEAU 1 — Dépendances inter-dépôts
- Dépend de : GOVERNANCE-HUB (règles de gouvernance, ADR, M3-BRANCH central)
- Dépend de : SKILLS (répertoire parent contenant le skill)

## NIVEAU 2 — Dépendances déclarées
- GOVERNANCE-HUB → gouvernance, règles M3 TREE, no-cycle
- SKILLS → conteneur du skill, catalog skills.index.yaml

## NIVEAU 3 — Services externes
- https://chat.deepseek.com/ (DeepSeek Chat — surface privée, authentifiée)

## Vérification de cycle
- Algorithme : DFS itératif
- Cycle détecté : NON
- Graphe : cdp-deepseek-navigation → GOVERNANCE-HUB, SKILLS

## Preuve d'absence de cycle
- Hash SHA-256 du graphe : 118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Contrat de sortie
[NO_CYCLE_CHECK] depot=cdp-deepseek-navigation strate=L4-TOOLS dependances=[GOVERNANCE-HUB, SKILLS, chat.deepseek.com] cycle_detecte=NON algo=DFS wal_hash=118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Référence
- **Skill** : D:\DO\WEB\TOOLS\SKILLS\cdp-deepseek-navigation\SKILL.md
- **URL canonique** : https://chat.deepseek.com/
