---
type: M3-TREE-ADR
version: "1.0.0"
status: active
date: "2026-11-24"
intent_hash: 0xM3_TREE_ADR_SKILL_CDP_EXT_DEEPSEEK_EXPORTER_20261124
gericode_version: "1.0"
stratum: L4-TOOLS
shard_id: G
turn_counter: 1
timestamp: "2026-11-24T03:15:00Z"
wal_reference: "WAL-0x243-M3-TREE-ADR-SKILL-CDP-EXT-DEEPSEEK-EXPORTER-001"
invariants:
  friction: 0.0
  entropy: 0.0
---

# M3-TREE-ADR — skill cdp-ext-deepseek-exporter

## NIVEAU 1 — Dépendances inter-dépôts
- Dépend de : GOVERNANCE-HUB (règles de gouvernance, ADR, M3-BRANCH central)
- Dépend de : SKILLS (répertoire parent contenant le skill)
- Dépend de : extension deepseek-exporter-upstream/chrome (implémentation cible)

## NIVEAU 2 — Dépendances déclarées
- GOVERNANCE-HUB → gouvernance, règles M3 TREE, no-cycle
- SKILLS → conteneur du skill, catalog skills.index.yaml
- deepseek-exporter-upstream/chrome → extension cible (manifest v3, upstream)

## NIVEAU 3 — Services externes
- https://chat.deepseek.com (cible d'export de conversations)

## Vérification de cycle
- Algorithme : DFS itératif
- Cycle détecté : NON
- Graphe : cdp-ext-deepseek-exporter → GOVERNANCE-HUB, SKILLS, deepseek-exporter-upstream/chrome

## Preuve d'absence de cycle
- Hash SHA-256 du graphe : 118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Contrat de sortie
[NO_CYCLE_CHECK] depot=cdp-ext-deepseek-exporter strate=L4-TOOLS dependances=[GOVERNANCE-HUB, SKILLS, deepseek-exporter-upstream/chrome, chat.deepseek.com] cycle_detecte=NON algo=DFS wal_hash=118a9bef122d358efc38e35bc72a3f454f94ab1b438ddecd8b3cc9b0e30fb4c7

## Référence
- **Skill** : D:\DO\WEB\TOOLS\SKILLS\cdp-ext-deepseek-exporter\SKILL.md
- **Extension** : D:\DO\WEB\TOOLS\L6-WORK\deepseek-exporter-upstream\chrome\
