---
type: INTENT
status: proposed
date: "2026-12-02"
intent_hash: 0xSHARD_SUPREME_AUFHEBUNG_001_20261202
id: INTENT-SHARD-SUPREME-AUFHEBUNG-001
title: "Aufhebung Shard Manager Supérieur + KG-L + KG-CAUSAL + engines événementiels causaux déterministes"
repo: gerivdb/SKILLS
author: gerivdb
created: "2026-12-02"
parent_intent: INTENT-SHARD-SUPREME-000
pipeline_pass: SHARD-SUPREME-AUFHEBUNG
---

# INTENT-SHARD-SUPREME-AUFHEBUNG-001

## Identite

- **ID** : INTENT-SHARD-SUPREME-AUFHEBUNG-001
- **Nom** : Aufhebung Shard Manager Supérieur + KG-L + KG-CAUSAL + engines événementiels causaux déterministes
- **Famille** : INFRA-SHARD-MANAGEMENT-AUFHEBUNG
- **Strate** : N+3 (orchestration) + N+2 (détection de lacunes)
- **Statut** : proposed
- **Cree** : 2026-12-02
- **Auteur** : gerivdb
- **Depends de** : INTENT-SHARD-SUPREME-000, ADR-2026-12-01-004-shard-supreme-manager-wazaa, KG-L (ontology_anchors.jsonl), KG-CAUSAL (schemas/kg_causal.yaml), TIMX, ROOTX, TALEX, CURX
- **Produit** : nœud unifié shard = observation (KG-CAUSAL) + terme ontologique (KG-L) + registre (DAX) + intervention do() (effet causal), protocole de pont 3-ways DAX↔KG-CAUSAL↔KG-L via WAZAA
- **Meta-outil** : skill-router, vex-citizen-enroller, cdp-manifest-validator

## Intent Hash

```yaml
intent_hash: "0xSHARD_SUPREME_AUFHEBUNG_001_20261202"
```

## Intention

Donner du sens aux événements observés par le Shard Manager Supérieur en les intégrant dans une chaîne événementielle causale déterministe : un shard n'est plus seulement une ligne de statut dans le registre DAX, il devient un nœud unifié ancré dans l'ontologie KG-L (signification), validé dans le graphe causal KG-CAUSAL (efficacité), extrait par TIMX (chronologie), vérifié par ROOTX (causalité), narré par TALEX (sens), et scruté par CURX (heuristiques de dérive).

## Probleme resolu

Le Shard Manager Supérieur (Phase 1-6 terminées) gère le cycle de vie des shards (création, fermeture, transfert de contexte, santé) sur 4 playgrounds (Gemini, DeepSeek, QWEN, Cline/VS Code) avec WAZAA comme bus et DAX comme registre. Mais il manque la couche de *sens* et de *causalité* : un shard fermé dans DAX n'a pas de conséquence dans le graphe causal, un message extrait verbatim n'est pas ancré dans l'ontologie KG-L, et il n'existe pas de pipeline déterministe qui transforme l'observation brute en explication causale validée.

Les engines ENV2 existants (TIMX, KG-CAUSAL, ROOTX, TALEX, CURX) incarnent déjà des briques de cette réflexion événementielle causale déterministe, mais ils ne sont pas reliés au Shard Manager Supérieur. L'AUFHEBUNG consiste à les intégrer sans les annuler : conserver ce qui fonctionne, transformer ce qui est cloisonné, créer le pont manquant.

## Modele / Architecture

### 3.1 Chaîne événementielle causale déterministe (pipeline CLM étendue)

```
[Adaptateur shard] --(événement shard)--> [WAZAA bus] --> [Registre DAX]
                                                   │
                                                   ▼
                                           [TIMX] extrait chronologie (logical time, Lamport)
                                                   │
                                                   ▼
                                           [KG-CAUSAL] graphe (observation/cause/effet)
                                                   │
                                                   ▼
                                           [ROOTX] valide cohérence causale (confiance, pas de cycle)
                                                   │
                                                   ▼
                                           [TALEX] narration big picture (Unified Semantic Graph)
                                                   │
                                                   ▼
                                           [CURX] heuristiques (reverse causality, contradiction, drift)
                                                   │
                                                   ▼
                                           [VOLTX] (destination narrative finale)
```

### 3.2 Nœud unifié shard

```yaml
unified_shard_node:
  shard:                     # Registre DAX (conservé)
    session_id: str
    playground: gemini|deepseek|qwen|cline
    status: active|closed
    last_message_hash_sha256: str
    utc_extraction: str
  semantics:                 # Ancrage KG-L (nouveau)
    qualified_term: str      # ex: shard_ouvert_systemique / shard_ferme_systemique
    definition: str
    intent_hash: str
    register: systemique
  causal:                    # Ancrage KG-CAUSAL (nouveau)
    node_type: observation|cause|effet
    causal_path: [node_id, ...]
    interventions: [{node_id, do_value, timestamp_utc}]
  temporal:                  # Ancrage TIMX (nouveau)
    logical_time: int        # Lamport clock
    event_chronology: [event_id, ...]
  validation:                # Ancrage ROOTX (nouveau)
    causal_confidence: f32
    causal_valid: bool
    cycle_free: bool
  narrative:                 # Ancrage TALEX (nouveau)
    unified_node_id: str
    narrative_summary: str
  drift:                     # Ancrage CURX (nouveau)
    contradiction_scan: bool
    drift_map: dict
  sync:                      # Pont 3-ways (nouveau)
    outbox_id: uuid
    dax_version: int
    kg_l_version: int
    kg_causal_version: int
    reconciled_at: str|null
```

### 3.3 Rôles des engines dans l'AUFHEBUNG

| Engine | Repo | Rôle dans l'AUFHEBUNG | Interface |
|--------|------|----------------------|-----------|
| **TIMX** | `D:\DO\WEB\TOOLS\L4-TOOLS\TIMX` | Extrait chronologie d'événements depuis logs/commits, logical time (Lamport clock), déterminisme M3 | 3 services Flask (8804/8805/8809), `CREATE_NO_WINDOW` |
| **KG-CAUSAL** | `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL` | Graphe causal (observation/cause/effet, arêtes CAUSES/PREVENTS/CONFOUNDS), do-calculus | `schemas/kg_causal.yaml`, `src/kg_causal/contract.py` |
| **ROOTX** | `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX` | Validateur de causalité systémique (cohérence, confiance, absence de cycles) avant inférence LLUX | Zig 0.15, `src/causal_validator.py` (client http://localhost:8030) |
| **TALEX** | `D:\DO\WEB\TOOLS\L4-TOOLS\TALEX` | Moteur narratif, Unified Semantic Graph, big picture sémantique cross-repo | `src/talex/core/unified_graph.py` (NodeKind, EdgeKind incluent CAUSES, EMITS, TRACKS, ORCHESTRATES) |
| **CURX** | `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX` | Heuristiques des 5 engines (reverse causality, contradiction scan, pattern interruption, drift map, steel-manning) | `CONCEPTS/05-ENGINES-HEURISTICS.md` (conceptuel, non implémenté) |

## Pipeline d'execution

```
[Adaptateur shard] --(topic shard.{playground})--> [WAZAA bus]
                                                  --> kilo.session.open/close
                                                  --> kilo.context.transfer
                                                  --> [Registre DAX]
                                                  --> [TIMX: extraction chronologie]
                                                  --> [KG-CAUSAL: graphe causal]
                                                  --> [ROOTX: validation causale]
                                                  --> [TALEX: narration big picture]
                                                  --> [CURX: détection de dérive]
                                                  --> [VOLTX: récit final]
```

## Conditions HITL

```yaml
hitl_conditions:
  auto: ["adaptateur_symbole_valide", "topic_wazaa_conforme", "timx_chronologie_extraite"]
  suggest: ["rootx_validation_causale", "talex_narration_big_picture", "curx_drift_map"]
  block: ["commit_message_contient_repo_etranger_majuscules", "aufhebung_sans_kg_l_qualified_term"]
```

## KEEL Conformance

```yaml
keel_gates:
  R1: "intent_hash declare : OUI"
  R2: "adr_backing : OUI (ADR-2026-12-01-004)"
  R3: "frontmatter_yaml valide : OUI"
  R4: "aucun nom de repo etranger en majuscules dans message commit : OUI"
  R5: "node_unifie_shard_observation_terme : OUI (schéma ci-dessus)"
  R6: "pont_3ways_dax_kg_causal_kg_l : OUI (outbox_3way)"
  R7: "engine_timx_rootx_talex_curx_integres : OUI (référencés dans ce INTENT)"
```

## Module cible

- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\INTENTS\INTENT-SHARD-SUPREME-AUFHEBUNG-001.md` (ce document)
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\` (pont WAZAA)
- `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\schemas\dax_shard_supreme_tables.sql` (registre DAX étendu)
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-L\ontology_anchors.jsonl` (ajout qualified_term shard_systemique)
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\schemas\kg_causal.yaml` (étendre si nécessaire)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TIMX\src\` (extraction chronologie)
- `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX\src\` (validation causale)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TALEX\src\talex\core\unified_graph.py` (nœud unifié)
- `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\CONCEPTS\05-ENGINES-HEURISTICS.md` (heuristiques)

## Contraintes NEXUS

- Tag [CONFORME_NEXUS]
- Règles KiloCode applicables : explicit-path-compliance, explicit-path-preflight, no-default-path-substitution, dom-empiricism, verbatim-fidelity, git-atomic-commit, hotl-execution-guardrails, win32-singleton-bind, win32-hidden-window-enforcement
- BDCP : clapet fermé, accès exclusivement via CDP port 9222 et bus WAZAA local (port 8200)

## References

- INTENT-SHARD-SUPREME-000 (parent)
- ADR-2026-12-01-004-shard-supreme-manager-wazaa
- ADR-2026-08-18-002-KIX-GENERIC-RUNNER-WRAPPER
- ADR-2026-08-20-COGNITIVE-RUNNERS-FRICTION-ANALYSIS
- ADR-KG-CAUSAL-001-20260916
- PRD-MOC-KG-CAUSAL-20260916
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-L\ontology_anchors.jsonl`
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-L\exports\domain_links.json`
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\schemas\kg_causal.yaml`
- `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX\README.md` (pipeline CLM: Observation→TIMX→KG-CAUSAL→LLUX→ROOTX→TALEX→VOLTX)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TALEX\README.md` (Unified Semantic Graph)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TIMX\README.md` (Timeline Event eXtractor)
- `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\CONCEPTS\05-ENGINES-HEURISTICS.md` (5 engines heuristiques)
