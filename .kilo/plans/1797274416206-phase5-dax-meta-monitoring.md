# Plan — Phase 5 : Méta-monitoring DAX — déduction automatique des gaps (ARGUS + NEXUS + DAX)

**Objectif** : Mettre en place une méta-logique de méta-monitoring ENV2 qui exploite la base DAX (`skills_database.db`) pour détecter, déduire et router automatiquement les gaps (trous, lacunes, écarts) entre systèmes — identités manquantes, écarts de remote, doublons SOT, repos sans identité — en s'appuyant sur ARGUS (détection, N+2), NEXUS (registre de gaps, N+4) et DAX (registre des preuves/registres, L1-INFRA), avec CTULU (L4) comme orchestrateur d'injection.

**Contexte** : Les Phases 1-4 ont révélé 101 écarts de remote, 5 doublons SOT, 1 repo dormant, et ~53 identités manquantes. Ces écarts ont été détectés par des audits ponctuels (Phase 1 lecture seule), pas par un méta-monitoring continu. Il n'existe pas de preuve qu'ARGUS et NEXUS participent actuellement à la déduction automatique de ces gaps via DAX (ADR-004 est en statut `proposed`, le routage gap→metacluster n'est pas pleinement opérationnel).

---

## Inventaire des intégrations DAX (état des lieux)

### Base DAX centrale
- **Fichier** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` (SQLite, WAL 0x243)
- **Schéma** (`init_skills_database.sql`) :
  - `proofs` : actions, entités, hash SHA-256, timestamp UTC, exit_code, fichiers modifiés, details, targetId, skill, citizen, url_fragment
  - `wal_entries` : journal append-only (provider, hash, text, timestamp, url)
  - `git_proofs` : repo, branche, action, sha256, timestamp, skill, citizen, status, details (FK vers proofs)

### Repos qui écrivent dans DAX (écritures proofs/wal_entries/git_proofs)
| Repo | Strate | Script(s) | Rôle |
|------|--------|-----------|------|
| gerivdb/CTULU | L4-TOOLS | `tools/scripts/register_ctulu_dax.py`, `update_dax_proofs.py`, `dax_n243_*_injection.py`, `dax_geometric_*` | Orchestrateur horizontal, injection M3/causale/géométrique |
| gerivdb/WISPX | L2-PLATFORM | `src/wisp/middleware.py`, `skills/*` | Middleware WISPX, géométrie, adapteurs |
| gerivdb/WEBX | L2-PLATFORM | `scripts/dax_geo_reader.py`, `dax_geo_emitter.py` | Géométrie, lecteurs/émetteurs |
| gerivdb/QUANTX | L2-PLATFORM | `src/wal_archiver.py`, `src/dax_geo_*` | Archivel WAL, géométrie |
| gerivdb/LOOPX | L3-CITIZENS | `utils/post-dax-register.py`, `dax_register_all_routines_auto.py` | Post-routines d'enregistrement |
| gerivdb/KIX | L1-INFRA | `scripts/daemon_watchdog.py` | Watchdog daemon |
| gerivdb/GeriCode | L2-PLATFORM | `scripts/dax-post-commit-logger.py`, `session-lifecycle.py` | Log post-commit, cycle de session |
| gerivdb/GOVERNANCE-HUB | L0-CANON | `SCORING/proof-engine.py` | Moteur de preuves/scoring |
| gerivdb/unified-design | L0-CANON | `scripts/meta-coherence-audit.py` | Audit méta-cohérence |
| gerivdb/BRAIN | L0-CANON | `libs/m3_core.py`, `libs/env2_core.py`, `libs/m3_synapse_broker/broker.py` | Core M3, broker synapse |
| gerivdb/WAZAA | L4-TOOLS | `src/wazaa_bus_citizens/dax_register_primitives.py` | Enregistrement primitives de causalité |
| gerivdb/mcp-registry-sync | L4-TOOLS | `sync_daemon.py` | Sync registre MCP |
| gerivdb/skill-repo-topology-verifier | L4-TOOLS | `verify_topology.py` | Vérification topologie repo |
| gerivdb/ENV3-repo | L0-CANON | `scripts/dax_register_sot.py`, `syngrep_dax.py`, `shard_continuity_daemon.py` | Enregistrement SOT, export, continuité |
| gerivdb/RAGX | L0-CANON | `scripts/dax_to_ragx_ingest.py` | Lecture DAX → ingestion RAGX |

### Repos qui lisent dans DAX (lecture seule)
| Repo | Strate | Script(s) | Rôle |
|------|--------|-----------|------|
| gerivdb/GATEWAY-MANAGER | L1-INFRA | `src/gateway_manager/managers/mcp_skill_gateway.py` | Lecteur compétences via DAX |
| gerivdb/BRAIN | L0-CANON | `libs/shard_self_audit/self_audit.py`, `libs/shard_bootstrap/discover.py` | Auto-audit, bootstrap |
| gerivdb/skill-repo-topology-verifier | L4-TOOLS | `verify_topology.py` | Lecture topologie |

### Registre cybernetic CTULU (lien vers DAX)
- `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\cybernetic-mapping-registry.yaml` : 15+ entités avec champ `dax_sot_ref` (ex: `dax://entity/CUBE_DAX_VIEWER`), `proof_status`, `proof_hash_sha256`, `target_repo`, `target_path`
- `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\dax_m3_mapping_view.yaml` : table DAX générée (M3 mapping ENV3→ENV2)
- `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU/tools/scripts/register_ctulu_dax.py` : inscription entités CTULU dans DAX

---

## Décisions architecturales

1. **DAX est la source de preuve centrale** : toutes les déductions de gaps doivent s'appuyer sur `skills_database.db` (preuves matérielles, hash SHA-256, timestamps UTC).
2. **ARGUS (N+2) = détecteur** : il scanne DAX + SOT + disque pour identifier les écarts (identités manquantes, remotes divergents, doublons).
3. **NEXUS (N+4) = registre de gaps** : il héberge `gap_registry.yaml` où chaque gap reçoit un `routed_to` (MC-001..MC-005) via le routeur CTULU.
4. **CTULU (L4) = orchestrateur d'injection** : il exécute `register_ctulu_dax.py` / `update_dax_proofs.py` pour écrire les preuves de détection dans DAX, et `gap_metacluster_router` pour router les gaps.
5. **Aucun fichier existant n'est écrasé** : seules des écritures append-only (proofs, wal_entries, git_proofs) et création de `gap_registry.yaml`.
6. **HITL** : la validation finale des gaps routés reste humaine (ADR-004 conditions HITL).

---

## Plan d'implémentation (tâches ordonnées)

### T0 — Inventaire des preuves DAX existantes (état de référence)
Interroger `skills_database.db` pour lister les preuves déjà enregistrées (proofs, git_proofs, wal_entries), par repo, skill, citizen. Identifier quels repos ont déjà des preuves et lesquels sont absents.
- Livrable : `dax_inventaire_preuves.json` + rapport sommaire.

### T1 — Cartification des liens DAX ← repos (registre d'intégration)
Produire un registre exhaustif des repos qui écrivent/lisent DAX, avec le script responsable, la table ciblée, et la fréquence. S'appuyer sur l'inventaire ci-dessus et le compléter par lecture des fichiers.
- Livrable : `registre-integrations-dax.yaml` (dans GOVERNANCE-HUB ou DAX).

### T2 — Détection automatique des gaps via DAX (moteur ARGUS-like)
Créer un script `detect-gaps-dax.py` qui interroge `skills_database.db` et croise avec `known_repositories.yaml` + état disque pour détecter :
- Repos sur disque sans preuve DAX (absence de `git_proofs` / `proofs`)
- Repos déclarés SOT mais sans preuve disque
- Écart remote (remote disque ≠ remote SOT, détectable via `git_proofs.details`)
- Identités manquantes (repos sans `REPO.yaml`, corrélés avec absence de preuve)
- Doublons SOT (multiples `git_proofs.repo` pour un même `full_name`)
- Livrable : `gaps-detectes.json` (liste des gaps avec type, severity, repo, preuve DAX associée).

### T3 — Routage des gaps vers NEXUS (gap_registry.yaml + routeur CTULU)
- Créer/alimenter `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\gap_registry.yaml` avec les gaps détectés (T2).
- Utiliser le routeur `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU/tools/gap_metacluster_router/gap_metacluster_router.py` (ADR-004) pour injecter `routed_to` (MC-001..MC-005) dans chaque gap.
- Livrable : `gap_registry.yaml` peuplé et routé.

### T4 — Écriture des preuves de détection dans DAX (CTULU)
Utiliser `register_ctulu_dax.py` / `update_dax_proofs.py` pour enregistrer dans DAX les preuves de chaque gap détecté (action `gap_detected`, hash SHA-256 du gap, timestamp UTC, skill `argus-gap-detector`, citizen `nexus-gap-registry`).
- Livrable : preuves DAX écrites (tables `proofs`, `wal_entries`).

### T5 — Validation et rapport de cohérence
- Relancer le script de détection (T2) pour confirmer que les gaps sont maintenant tracés dans DAX.
- Vérifier que `gap_registry.yaml` contient tous les gaps avec un `routed_to`.
- Rapport final Phase 5 : nombre de gaps détectés, routés, inscrits dans DAX, et recommandations de résolution (lien avec Phase 4 identités).
- Livrable : `RAPPORT-PHASE5-META-MONITORING-DAX.md`.

---

## Risques

- Concurrence d'écriture SQLite (WAL) si plusieurs scripts écrivent en parallèle : utiliser des transactions sérialisées.
- Schéma DAX incomplet pour certains types de gaps (ex: pas de table dédiée "gaps") : stocker dans `proofs` avec `action='gap_detected'`.
- ADR-004 en statut `proposed` : le routage n'est pas encore accepté constitutionnellement ; prévoir une validation HITL avant promotion.
- Doublon de preuves si le script est relancé : vérifier l'existence avant insertion (hash SHA-256).

---

## Validation attendue

- [ ] `dax_inventaire_preuves.json` produit (T0).
- [ ] `registre-integrations-dax.yaml` produit (T1).
- [ ] `gaps-detectes.json` produit avec tous les écarts Phase 1-4 (T2).
- [ ] `gap_registry.yaml` peuplé et routé (T3).
- [ ] Preuves DAX écrites pour chaque gap (T4).
- [ ] Rapport Phase 5 produit et cohérent avec les rapports Phase 1-4 (T5).

---

## Fichiers attendus

- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\detect-gaps-dax.py`
- `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\dax_inventaire_preuves.json`
- `D:\DO\WEB\TOOLS\L1-INFRA\DAX\registre-integrations-dax.yaml`
- `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\gaps-detectes.json`
- `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\gap_registry.yaml` (peuplé + routé)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\phase5\RAPPORT-PHASE5-META-MONITORING-DAX.md`

---

**Auteur** : Kilo (Architect)
**Date** : 2026-12-14
**Statut** : prêt pour implémentation
**Dépendances** : Phases 1-4 terminées (identités créées, écart REPO-STANDARDS corrigé)
