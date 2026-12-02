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
- **Depends de** : INTENT-SHARD-SUPREME-000, ADR-2026-12-01-004-shard-supreme-manager-wazaa, KG-L (ontology_anchors.jsonl), KG-CAUSAL (schemas/kg_causal.yaml), TIMX, ROOTX, TALEX, CURX, RAGX (D:\DO\WEB\TOOLS\L0-CANON\RAGX, pont ENV2↔ENV3), NotebookLM (ENV3 vault, GOVERNANCE-HUB/REGISTERS/NOTEBOOKLM_REGISTRY.yaml), ADR-0209 (NotebookLM reverse engineering interdit sur ENV2)
- **Produit** : nœud unifié shard = observation (KG-CAUSAL) + terme ontologique (KG-L) + registre (DAX) + intervention do() (effet causal) + pont ENV3 (RAGX ragx_bridge port 8853, zéro egress, clapet BDCP localhost:18000) + WAL entry (schemas/wal.schema.json), protocole de pont 4-ways DAX↔KG-CAUSAL↔KG-L↔RAGX/NotebookLM via WAZAA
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
  env3:                      # Pont ENV2↔ENV3 via RAGX (nouveau)
    wal_entry:               # RAGX WAL (schemas/wal.schema.json)
      timestamp_utc: str
      session_id: str
      vault: str             # Nom/ID du vault NotebookLM source
      query: str
      model: str             # gemini-2.5-flash, gemini-1.5-pro
      chunks_count: int
      answer: str
      checksum: str          # Hash SHA-256 de la réponse
      dry_run: bool
    keep_causal_format: str  # Format de sérialisation de la causalité côté ENV3 (Keep Causal)
    notebooklm_vault: str    # Vault de référence ENV3 (33 notebooks, 16 entrées registre)
    ragx_bridge_endpoint: str # http://localhost:8853 (port 8853, zéro egress, clapet BDCP localhost:18000 ENV3)
    outbox_4way_id: uuid     # Extension de outbox_3way vers RAGX/NotebookLM
    env3_reconciled_at: str|null
```

### 3.3 Rôles des engines dans l'AUFHEBUNG

| Engine | Repo | Rôle dans l'AUFHEBUNG | Interface |
|--------|------|----------------------|-----------|
| **TIMX** | `D:\DO\WEB\TOOLS\L4-TOOLS\TIMX` | Extrait chronologie d'événements depuis logs/commits, logical time (Lamport clock), déterminisme M3 | 3 services Flask (8804/8805/8809), `CREATE_NO_WINDOW` |
| **KG-CAUSAL** | `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL` | Graphe causal (observation/cause/effet, arêtes CAUSES/PREVENTS/CONFOUNDS), do-calculus | `schemas/kg_causal.yaml`, `src/kg_causal/contract.py` |
| **ROOTX** | `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX` | Validateur de causalité systémique (cohérence, confiance, absence de cycles) avant inférence LLUX | Zig 0.15, `src/causal_validator.py` (client http://localhost:8030) |
| **TALEX** | `D:\DO\WEB\TOOLS\L4-TOOLS\TALEX` | Moteur narratif, Unified Semantic Graph, big picture sémantique cross-repo | `src/talex/core/unified_graph.py` (NodeKind, EdgeKind incluent CAUSES, EMITS, TRACKS, ORCHESTRATES) |
| **CURX** | `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX` | Heuristiques des 5 engines (reverse causality, contradiction scan, pattern interruption, drift map, steel-manning) | `CONCEPTS/05-ENGINES-HEURISTICS.md` (conceptuel, non implémenté) |
| **RAGX** | `D:\DO\WEB\TOOLS\L0-CANON\RAGX` | Pont ENV2↔ENV3 (zéro egress direct, clapet BDCP localhost:18000 côté ENV3, port 8853). Ingestion/export NotebookLM, WAL traçable, grounding check via CUBE-A, bridge LOOPX | `ragx_bridge.py`, `schemas/wal.schema.json`, `notebooklm/`, `gemini/`, `combined/`, `context/current_session.json`, `WAL/0x243.log` |
| **NotebookLM** | `ENV3` (Google) | Vault de référence ENV3 (33 notebooks, 16 entrées registre GOVERNANCE-HUB/REGISTERS/NOTEBOOKLM_REGISTRY.yaml). Pas d'API publique, mode hors-bande uniquement (ADR-0209). Destination narrative des récits TALEX, source de contexte pour les shards | `NOTES-REFERENCE-NOTEBOOKLM-GEMINI.md`, `GOVERNANCE-HUB/scripts/nlm-hub.ps1` (inopérante, défauts B1-B4 à corriger)

### 3.4 Mapping ENV3 — RAGX, Keep Causal, NotebookLM (pont ENV2↔ENV3)

L'AUFHEBUNG s'étend à ENV3 via RAGX, le pont canonique ENV2↔ENV3 (strate L0-CANON). RAGX opère en **zéro egress direct** depuis ENV2 : tout appel vers NotebookLM/Gemini passe par le clapet BDCP `localhost:18000` côté ENV3. Le pont expose `ragx_bridge.py` sur le port 8853 avec trois endpoints : `/health`, `/sync` (relais NotebookLM), `/context` (injection contexte ENV2, hash Merkle SHA-256).

**Chaîne ENV2→ENV3** :
```
[Shard fermé DAX] --(événement)--> [WAZAA bus] --> [Registre DAX]
                                                   │
                                                   ▼
                                           [TIMX] chronologie
                                                   │
                                                   ▼
                                           [KG-CAUSAL] graphe causal
                                                   │
                                                   ▼
                                           [ROOTX] validation causale
                                                   │
                                                   ▼
                                           [TALEX] narration big picture
                                                   │
                                                   ▼
                                           [RAGX ragx_bridge 8853] --(zéro egress, clapet BDCP 18000)--> [NotebookLM ENV3 (vault)]
                                                                                                                   │
                                                                                                                   ▼
                                                                                                           [Gemini ENV3] (réponse synthétisée)
                                                                                                                   │
                                                                                                                   ▼
                                                                                                           [Reexport Markdown/YAML → RAGX context/ → WAL]
```

**Keep Causal format ENV3** : le format de sérialisation de la causalité côté ENV3 doit pouvoir recevoir un événement shard ENV2 (DAX: status=closed, hash SHA-256 du dernier message) sans perdre son intégrité causale. Le format Keep Causal ENV3 doit contenir : l'identifiant du shard source, le statut, le hash verbatim, l'horodatage UTC, et l'arête causale associée (CAUSES/PREVENTS/CONFOUNDS).

**NotebookLM comme nœud causal** : un vault NotebookLM (33 notebooks, 16 entrées registre) peut être modélisé comme un nœud d'observation dans KG-CAUSAL. Les arêtes CAUSES/PREVENTS/CONFOUNDS lient un vault NotebookLM à un shard fermé dans DAX : le shard cause l'ingestion dans le vault, le vault confond (variable latente) la réponse Gemini, et l'effet est le récit reexporté.

**Mode hors-bande (ADR-0209)** : aucun package notebooklm-py, aucun serveur MCP stdio, aucun cookie/token stocké sur ENV2. L'injection vers NotebookLM se fait en mode hors-bande (export manuel via navigateur CDP sous proxy). Le reexport ENV3→ENV2 utilise Markdown/YAML versionnable vers `RAGX/context/current_session.json` puis WAL.

**Règle de précédence** : en cas de contradiction, l'ADR (ADR-0209, ADR-0207) l'emporte sur les notes de travail RAGX (`NOTES-REFERENCE-NOTEBOOKLM-GEMINI.md`).

## 4. Pipeline d'exécution (étendu ENV3)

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
                                                  --> [RAGX ragx_bridge 8853: injection contexte ENV2 → NotebookLM ENV3]
                                                  --> [NotebookLM ENV3: vault de référence]
                                                  --> [Gemini ENV3: réponse synthétisée]
                                                  --> [Reexport Markdown/YAML → RAGX context/ → WAL (schemas/wal.schema.json)]
                                                  --> [VOLTX: récit final]
```

## 5. Conditions HITL (étendues ENV3)

```yaml
hitl_conditions:
  auto: ["adaptateur_symbole_valide", "topic_wazaa_conforme", "timx_chronologie_extraite"]
  suggest: ["rootx_validation_causale", "talex_narration_big_picture", "curx_drift_map", "ragx_wal_entry", "notebooklm_hors_bande_export"]
  block: ["commit_message_contient_repo_etranger_majuscules", "aufhebung_sans_kg_l_qualified_term", "notebooklm_py_install_sur_env2", "notebooklm_mcp_stdio_sur_env2"]
```

## 6. KEEL Conformance (étendu ENV3)

```yaml
keel_gates:
  R1: "intent_hash declare : OUI"
  R2: "adr_backing : OUI (ADR-2026-12-01-004)"
  R3: "frontmatter_yaml valide : OUI"
  R4: "aucun nom de repo etranger en majuscules dans message commit : OUI"
  R5: "node_unifie_shard_observation_terme : OUI (schéma ci-dessus)"
  R6: "pont_3ways_dax_kg_causal_kg_l : OUI (outbox_3way)"
  R7: "engine_timx_rootx_talex_curx_integres : OUI (référencés dans ce INTENT)"
  R8: "pont_env3_ragx_notebooklm_keep_causal : OUI (outbox_4way, WAL schemas/wal.schema.json, clapet BDCP 18000)"
  R9: "adR_0209_respecte : OUI (pas de notebooklm-py, pas de MCP stdio, pas de cookies sur ENV2)"
```

## 7. Module cible (étendu ENV3)

- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\INTENTS\INTENT-SHARD-SUPREME-AUFHEBUNG-001.md` (ce document)
- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\waaza-shard-bus-gateway\` (pont WAZAA)
- `D:\DO\WEB\TOOLS\L1-INFRA\GATEWAY-MANAGER\schemas\dax_shard_supreme_tables.sql` (registre DAX étendu)
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-L\ontology_anchors.jsonl` (ajout qualified_term shard_systemique, shard_env3_pont)
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\schemas\kg_causal.yaml` (étendre si nécessaire pour NotebookLM vault comme nœud observation)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TIMX\src\` (extraction chronologie)
- `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX\src\` (validation causale)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TALEX\src\talex\core\unified_graph.py` (nœud unifié)
- `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\CONCEPTS\05-ENGINES-HEURISTICS.md` (heuristiques)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\ragx_bridge.py` (pont ENV2↔ENV3, port 8853)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\schemas\wal.schema.json` (schéma WAL à étendre pour causalité)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\context\current_session.json` (contexte ENV2 injecté)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\WAL/0x243.log` (trace d'exécution)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\notebooklm/`, `D:\DO\WEB\TOOLS\L0-CANON\RAGX\gemini/`, `D:\DO\WEB\TOOLS\L0-CANON\RAGX\combined/` (connecteurs ENV3)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\REGISTERS\NOTEBOOKLM_REGISTRY.yaml` (16 entrées vault)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\ADR\ADR-0209-notebooklm-reverse-engineering-ecosystem-benchmark.md` (interdiction notebooklm-py/MCP stdio sur ENV2)

## 8. Contraintes NEXUS

- Tag [CONFORME_NEXUS]
- Règles KiloCode applicables : explicit-path-compliance, explicit-path-preflight, no-default-path-substitution, dom-empiricism, verbatim-fidelity, git-atomic-commit, hotl-execution-guardrails, win32-singleton-bind, win32-hidden-window-enforcement
- BDCP : clapet fermé, accès exclusivement via CDP port 9222 et bus WAZAA local (port 8200), RAGX zéro egress via clapet BDCP localhost:18000 ENV3

## 9. References (étendues ENV3)

- INTENT-SHARD-SUPREME-000 (parent)
- ADR-2026-12-01-004-shard-supreme-manager-wazaa
- ADR-2026-08-18-002-KIX-GENERIC-RUNNER-WRAPPER
- ADR-2026-08-20-COGNITIVE-RUNNERS-FRICTION-ANALYSIS
- ADR-KG-CAUSAL-001-20260916
- ADR-0209-notebooklm-reverse-engineering-ecosystem-benchmark (interdiction notebooklm-py/MCP stdio ENV2)
- ADR-0207 (mode HYBRIDE sous HITL explicite)
- PRD-MOC-KG-CAUSAL-20260916
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-L\ontology_anchors.jsonl`
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-L\exports\domain_links.json`
- `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\schemas\kg_causal.yaml`
- `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX\README.md` (pipeline CLM: Observation→TIMX→KG-CAUSAL→LLUX→ROOTX→TALEX→VOLTX)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TALEX\README.md` (Unified Semantic Graph)
- `D:\DO\WEB\TOOLS\L4-TOOLS\TIMX\README.md` (Timeline Event eXtractor)
- `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\CONCEPTS\05-ENGINES-HEURISTICS.md` (5 engines heuristiques)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\README.md` (pont ENV2↔ENV3, architecture hybride)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\NOTES-REFERENCE-NOTEBOOKLM-GEMINI.md` (NotebookLM/Gemini ENV3, ADR-0209, mode hors-bande)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\schemas\wal.schema.json` (schéma WAL entry)
- `D:\DO\WEB\TOOLS\L0-CANON\RAGX\ragx_bridge.py` (pont HTTP local port 8853)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\REGISTERS\NOTEBOOKLM_REGISTRY.yaml` (16 entrées vault)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\nlm-hub.ps1` (CLI dispatch, inopérante défauts B1-B4)

