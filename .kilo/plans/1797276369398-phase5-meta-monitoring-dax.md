# Plan — Phase 5 : Méta-monitoring DAX — déduction automatique des gaps

**IntentHash** : 0xPHASE5_META_MONITORING_DAX_20261214  
**Statut** : Prêt pour implémentation  
**Auteur** : Kilo (Architect)  
**Date** : 2026-12-14  
**Dépendances** : Phases 1-4 terminées (identités créées, écart REPO-STANDARDS corrigé)  
**ADR** : ADR-004 (status: proposed) — HITL requis avant promotion du routage

---

## Objectif

Mettre en place un méta-monitoring ENV2 exploitant la base DAX (`skills_database.db`) pour détecter, déduire et router automatiquement les gaps entre systèmes, en s'appuyant sur ARGUS (détection N+2), NEXUS (registre de gaps N+4), DAX (registre des preuves L1-INFRA) et CTULU (orchestrateur d'injection L4).

## Périmètre & invariants

- DAX est la source de preuve centrale : aucune déduction de gap ne s'appuie sur une source hors `skills_database.db` (hash SHA-256, timestamps UTC, proofs matérielles).
- Aucun fichier existant n'est écrasé : écritures append-only (proofs, wal_entries, git_proofs) + création de `gap_registry.yaml`.
- Concurrence SQLite WAL : transactions sérialisées, préflight hash SHA-256 avant insertion pour éviter les doublons de preuves.
- ADR-004 en statut `proposed` : le routage `gap→metacluster` n'est pas constitutionnellement accepté → validation HITL obligatoire avant promotion.
- Le routeur existant `gap_metacluster_router.py` gère l'indentation YAML de manière agnostique ; il ajoute le champ `routed_to` sans écraser les autres champs.

## Décisions architecturales

| Décision | Justification |
|---|---|
| `gap_registry.yaml` dans `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\` | NEXUS est le registre des gaps (design.yaml déclare `gap_registry: gap_registry.yaml`) |
| Détection via `detect-gaps-dax.py` dans GOVERNANCE-HUB `scripts/` | ARGUS-like detector, positionné dans le stratum de gouvernance L0-CANON |
| Stockage des preuves de gaps dans `proofs` avec `action='gap_detected'` | Pas de table dédiée `gaps` dans le schéma DAX ; `proofs` est la table fourre-tout |
| Utilisation de `register_ctulu_dax.py` / `update_dax_proofs.py` pour écrire dans DAX | Scripts CTULU existants, idempotents (préflight hash avant insert) |
| Routed_to via `gap_metacluster_router.py` avec `--registry` ciblé sur NEXUS | Routeur existant, accepte n'importe quel chemin de registre via `--registry` |
| Types de gaps : `missing_remote`, `missing_identity`, `missing_dax_proof`, `sot_disk_mismatch`, `sot_duplicate` | Types spécifiques Phase 5, mappés par défaut vers MC-002_GOVERNANCE (ou MC-003 pour remote, MC-005 pour identity) |

## Tâches ordonnées

### T0 — Inventaire des preuves DAX existantes (état de référence)

**Script** : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\dax_inventaire_preuves.py` (nouveau)

Interroger `skills_database.db` :
- `proofs` : grouper par `skill`, `citizen`, `action`, `entity_name`
- `git_proofs` : lister les `repo` distincts avec preuve
- `wal_entries` : lister les `provider` distincts

Identifier les repos présents sur disque (via `known_repositories.yaml` + état disque) qui n'ont aucune preuve DAX.

**Livrable** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\dax_inventaire_preuves.json` + rapport sommaire (stdout).

### T1 — Cartification des liens DAX ← repos (registre d'intégration)

Produire `D:\DO\WEB\TOOLS\L1-INFRA\DAX\registre-integrations-dax.yaml` :
- Pour chaque repo : strate, script(s) écrivant dans DAX, table ciblée, fréquence (déclarée dans le script ou `N/A`).
- Séparer écriveurs / lecteurs.
- S'appuyer sur l'inventaire du plan (tableau fourni) et compléter par lecture des fichiers si nécessaire.

### T2 — Détection automatique des gaps via DAX (moteur ARGUS-like)

**Script** : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\detect-gaps-dax.py`

Interroger `skills_database.db` et croiser avec `known_repositories.yaml` + état disque pour détecter :

1. **Repos sur disque sans preuve DAX** : repos dans `known_repositories.yaml` dont `local_path` existe sur disque mais absent de `git_proofs.repo` et `proofs.entity_name`.
2. **Repos déclarés SOT mais sans preuve disque** : `local_path` absent du disque.
3. **Écart remote** : `git_proofs.details.remote` ≠ `known_repositories.yaml` `remote` pour un même `repo`.
4. **Identités manquantes** : repos sans `REPO.yaml` à la racine de `local_path`, corrélé avec absence de preuve DAX.
5. **Doublons SOT** : plusieurs entrées `known_repositories.yaml` avec le même `repo` / `full_name` et des `local_path` différents.

Chaque gap reçoit : `id` (généré `gap-XXX`), `type`, `severity` (high/medium/low), `repo`, `local_path`, `remote_sot`, `remote_disk`, `dax_proof_hash` (SHA-256 du contenu du gap), `timestamp_utc`, `status: open`.

**Livrable** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\gaps-detectes.json`.

### T3 — Routage des gaps vers NEXUS (gap_registry.yaml + routeur CTULU)

Créer `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\gap_registry.yaml` avec les gaps détectés (T2). Format :

```yaml
---
type: GAP_REGISTRY
version: "1.0.0"
intent_hash: 0xNEXUS_GAP_REGISTRY_20261214
governance: gerivdb/NEXUS
status: active
created: "<timestamp_utc>"
updated: "<timestamp_utc>"

gaps:
  - id: gap-001
    type: missing_remote
    severity: high
    status: open
    repo: gerivdb/EXEMPLE
    local_path: "..."
    remote_sot: "..."
    remote_disk: "..."
    message: "..."
    dax_proof_hash: "..."
    timestamp_utc: "..."
```

Lancer `gap_metacluster_router.py` avec `--registry D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\gap_registry.yaml` pour injecter `routed_to` (MC-001..MC-005) dans chaque gap.

**Livrable** : `gap_registry.yaml` peuplé et routé.

### T4 — Écriture des preuves de détection dans DAX (CTULU)

Utiliser `register_ctulu_dax.py` (ou un wrapper dérivé) / `update_dax_proofs.py` pour enregistrer dans `skills_database.db` :

- `proofs` : `action='gap_detected'`, `hash_sha256` = hash du gap, `skill='argus-gap-detector'`, `citizen='nexus-gap-registry'`, `details` = JSON du gap.
- `wal_entries` : une entrée par gap détecté, `provider='argus-gap-detector'`.

Préflight : vérifier l'existence (hash) avant insertion pour éviter les doublons si le script est relancé.

**Livrable** : preuves DAX écrites (tables `proofs`, `wal_entries`).

### T5 — Validation et rapport de cohérence

- Relancer `detect-gaps-dax.py` (T2) pour confirmer que les gaps sont maintenant tracés dans DAX.
- Vérifier que `gap_registry.yaml` contient tous les gaps avec un `routed_to`.
- Rapport final Phase 5 : nombre de gaps détectés, routés, inscrits dans DAX, recommandations de résolution (lien Phase 4 identités).

**Livrable** : `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\phase5\RAPPORT-PHASE5-META-MONITORING-DAX.md`.

---

## Fichiers attendus (livrables)

| Fichier | Tâche | Rôle |
|---|---|---|
| `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\dax_inventaire_preuves.py` | T0 | Script d'inventaire des preuves DAX |
| `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\dax_inventaire_preuves.json` | T0 | État de référence des preuves DAX |
| `D:\DO\WEB\TOOLS\L1-INFRA\DAX\registre-integrations-dax.yaml` | T1 | Registre des intégrations DAX ← repos |
| `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\detect-gaps-dax.py` | T2 | Moteur de détection des gaps |
| `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\gaps-detectes.json` | T2 | Liste des gaps détectés |
| `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\gap_registry.yaml` | T3 | Registre de gaps peuplé + routé |
| `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\phase5\RAPPORT-PHASE5-META-MONITORING-DAX.md` | T5 | Rapport final Phase 5 |

---

## Prévention erreurs cycliques

1. **Doublon de preuves DAX** : avant toute insertion dans `proofs`/`wal_entries`, vérifier l'existence via hash SHA-256 (`SELECT id FROM proofs WHERE action=? AND hash_sha256=?`). Si existe → skip.
2. **Doublon de gaps dans gap_registry.yaml** : avant d'ajouter un gap, vérifier que l'`id` n'existe pas déjà dans le fichier.
3. **Reloop détection→écriture→détection** : T5 relance la déduction uniquement pour validation (lecture seule), sans réinjecter de nouveaux gaps déjà routés.
4. **Concurrent SQLite WAL** : utiliser une seule connexion avec transactions sérialisées (`BEGIN IMMEDIATE` / `COMMIT`) pour l'écriture des preuves.
5. **HITL avant promotion** : ADR-004 est `proposed` ; le routage `routed_to` est écrit mais la résolution des gaps reste bloquée par HITL (conditions dans ADR-004 : `gap.severity == high AND metacluster == MC-002` → ADR requis avant résolution).

---

## Validation attendue

- [ ] `dax_inventaire_preuves.json` produit (T0)
- [ ] `registre-integrations-dax.yaml` produit (T1)
- [ ] `gaps-detectes.json` produit avec tous les écarts Phase 1-4 (101 écarts de remote, 5 doublons SOT, 1 repo dormant, ~53 identités manquantes) (T2)
- [ ] `gap_registry.yaml` peuplé et tous les gaps ont un `routed_to` (T3)
- [ ] Preuves DAX écrites pour chaque gap (tables `proofs`, `wal_entries`) (T4)
- [ ] Rapport Phase 5 produit et cohérent avec les rapports Phase 1-4 (T5)
- [ ] Relance de `detect-gaps-dax.py` ne crée pas de doublons de preuves (idempotence)

---

## Risques

| Risque | Atténuation |
|---|---|
| ADR-004 `proposed` → routage non accepté constitutionnellement | HITL obligatoire avant toute résolution de gap ; le plan ne fait que préparer le routage |
| Pas de table `gaps` dédiée dans DAX | Stockage dans `proofs` avec `action='gap_detected'` (décision validée dans le plan) |
| Doublon de preuves si relance du script | Préflight hash SHA-256 avant insertion |
| Concurrence d'écriture SQLite WAL | Transactions sérialisées, une connexion à la fois |
| Format YAML différent CTULU vs NEXUS | Le routeur ajoute `routed_to` de manière agnostique (indentation dynamique) |

---

## Ouvertures / questions en suspens

Aucune. Le plan est implementation-ready.

---

## Référence ontologique

Le concept de méta-monitoring mis en œuvre par cette Phase 5 est déclaré ontologiquement dans ONTOLOGY :

| Élément | Valeur |
|---|---|
| **Terme** | `meta_monitoring` |
| **URN** | `urn:gerivdb:term:META_MONITORING` |
| **IntentHash** | `0xMETA_MONITORING_ONTOLOGIE_DAX_20261214` |
| **Déclaration terme** | `ONTOLOGY/core/term_registry.yaml` (status: PROPOSED) |
| **Déclaration concept** | `ONTOLOGY/ONTOLOGY.yaml` (id: meta_monitoring, layer: L1_INFRA, status: active) |
| **Concept N→N+4** | `ONTOLOGY/concepts/meta-monitoring.md` (status: proposed) |
| **Gate ontologique** | `ontology-term-gate.py --strict` → exit 0 (0 ABSENT, 3 CONFORME) |
| **Règle de preuve** | `filesystem-proof-over-cli-negative` (proof disque primaire, hash SHA-256, timestamp UTC) |
| **Rattachement** | Phase 5 DAX = implémentation concrète du composant Reflexivity (méta-monitoring des checks) de la conscience cybernétique globale |

