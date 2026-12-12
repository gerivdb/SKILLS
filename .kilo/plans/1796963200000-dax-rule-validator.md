# Plan — CLAWX-Validator : Validateur d'invariants Rust/Rhai + Primitives M3

**Objectif :** Créer un validateur d'invariants léger ("bare-metal") qui lit la base SOT DAX (`dax_sot.db`), vérifie les règles invariantes via un moteur de règles Rhai, et retourne un code de sortie 0 (OK) ou 1 (invariante violée). Le plan inclut l'ajout des primitives M3, des citizens M3, des skills associés, et de 4 nouvelles règles RHAI pour atteindre 25 vérifications passées.

---

## 1. Décisions architecturales

| Décision | Justification |
|----------|---------------|
| **Langage : Rust** | Compilation native, démarrage rapide sur Z600 (Xeon E5620), faible empreinte mémoire |
| **Moteur de règles : Rhai** | Sandboxé, script texte simple, séparation logique/règles vs code machine |
| **Source de vérité : `dax_sot.db`** | Lecture via `rusqlite` directement (pas de subprocess Python) |
| **Règles invariantes : 21 existantes + 4 nouvelles M3** | 25 vérifications au total |
| **Code de sortie : 0 ou 1** | Preuve par le code retour, compatible avec les scripts d'orchestration existants |
| **Primitives M3** | Table `m3_primitives` dans SQLite pour le mapping branche ↔ cible CDP, boucles de feedback, synapse, acyclicité |

---

## 2. Schéma SQLite prévu (mise à jour de `dax_sot_schema.sql`)

### Table `m3_primitives` (nouvelle)
```
id TEXT PRIMARY KEY,
name TEXT NOT NULL,
type TEXT NOT NULL,          -- 'driver', 'loop', 'branch', 'tree', 'synapse'
description TEXT,
capabilities TEXT,           -- JSON array sérialisé
invoke_when TEXT,            -- JSON array sérialisé
dependencies TEXT,           -- JSON array sérialisé
path TEXT,
version TEXT DEFAULT '1.0.0',
created TEXT DEFAULT CURRENT_TIMESTAMP,
updated_at TEXT DEFAULT CURRENT_TIMESTAMP
```

### Table `m3_branch_mapping` (nouvelle)
```
id INTEGER PRIMARY KEY AUTOINCREMENT,
target_id TEXT NOT NULL,     -- target_id CDP
branch_id TEXT NOT NULL,     -- branche M3 associée
mapping_type TEXT NOT NULL,  -- 'cdp_to_branch', 'branch_to_cdp'
created TEXT DEFAULT CURRENT_TIMESTAMP,
status TEXT DEFAULT 'active'
```

### Table `m3_loop_session` (nouvelle)
```
id INTEGER PRIMARY KEY AUTOINCREMENT,
session_id TEXT NOT NULL,
loop_type TEXT NOT NULL,     -- 'boot', 'closeout', 'wal_append'
status TEXT NOT NULL DEFAULT 'open',  -- 'open', 'closed'
started_at TEXT DEFAULT CURRENT_TIMESTAMP,
closed_at TEXT,
proof_hash TEXT
```

### Index
```
CREATE INDEX IF NOT EXISTS idx_m3_primitives_type ON m3_primitives(type);
CREATE INDEX IF NOT EXISTS idx_m3_branch_mapping_target ON m3_branch_mapping(target_id);
CREATE INDEX IF NOT EXISTS idx_m3_branch_mapping_branch ON m3_branch_mapping(branch_id);
CREATE INDEX IF NOT EXISTS idx_m3_loop_session_id ON m3_loop_session(session_id);
```

---

## 3. Citizens manquants (6 citizens à créer)

| Citizen | ID | Strate | Rôle | Dépendances | Fichiers |
|---------|-----|--------|------|-------------|----------|
| **M3 Driver** | `M3_DRIVER` | L3_EMERGENCE | Pilote les topologies M3, résolve les cibles CDP, exécution d'étapes CDP | `M3TREE`, `M3SYNAPSE`, `browser-conductor` | `CITIZEN.md`, `manifest.json`, `run.ps1`, `vex.yaml`, `tests/` |
| **M3 Loop** | `M3_LOOP` | L3_EMERGENCE | Boucles de feedback M3, gestion des cycles d'autopoïèse | `M3_DRIVER`, `M3_SYNAPSE`, `WAZAA` | idem |
| **M3 Branch** | `M3_BRANCH` | L3_EMERGENCE | Mapping branches M3 ↔ git, gestion des worktrees M3 | `M3_DRIVER`, `git-hook-manager`, `shard-manager` | idem |
| **M3 Tree** | `M3_TREE` | L3_EMERGENCE | Gestion de l'arbre M3, invariants de structure, détection de cycles | `M3_DRIVER`, `M3_BRANCH` | idem |
| **M3 Synapse** | `M3_SYNAPSE` | L3_EMERGENCE | Communication inter-nœuds M3, propagation des preuves | `M3_DRIVER`, `WAZAA`, `HERMES` | idem |
| **CDP Session Manager** | `CDP_SESSION_MANAGER` | L3_EMERGENCE | Orchestration CDP Profil 2 (9222), gestion des sessions Chromium | `browser-conductor`, `chromium-profile2-agent`, `M3_DRIVER` | idem |

### Structure de chaque citizen
```
citizens/<id>/
├── CITIZEN.md          # Définition du citizen (id, name, role, stratum, status, path, entry_point, capabilities, invoke_when, intent_hash, adr, dependencies)
├── manifest.json       # Version JSON du CITIZEN.md
├── run.ps1             # Wrapper PowerShell d'invocation
├── vex.yaml            # Déclaration de processus résident (VEX)
└── tests/
    └── test_<id>_citizen.py  # Tests unitaires
```

---

## 4. Skills manquants (7 skills à créer)

| Skill | ID | Citizen lié | Rôle | Statut |
|-------|-----|-------------|------|--------|
| `m3-driver-citizen` | `m3-driver-citizen` | M3_DRIVER | Wrapper invoquant citizen M3_DRIVER | À créer |
| `m3-loop-citizen` | `m3-loop-citizen` | M3_LOOP | Wrapper invoquant citizen M3_LOOP | À créer |
| `m3-branch-citizen` | `m3-branch-citizen` | M3_BRANCH | Wrapper invoquant citizen M3_BRANCH | À créer |
| `m3-tree-citizen` | `m3-tree-citizen` | M3_TREE | Wrapper invoquant citizen M3_TREE | À créer |
| `m3-synapse-citizen` | `m3-synapse-citizen` | M3_SYNAPSE | Wrapper invoquant citizen M3_SYNAPSE | À créer |
| `cdp-session-manager-citizen` | `cdp-session-manager-citizen` | CDP_SESSION_MANAGER | Wrapper invoquant citizen CDP_SESSION_MANAGER | À créer |
| `clawx-validator-citizen` | `clawx-validator-citizen` | CLAWX_VALIDATOR | Wrapper invoquant le validateur Rust/RHAI | À créer |

### Structure de chaque skill
```
<skill-id>/
├── SKILL.md            # Description, rôle, capacités, déclencheurs, dépendances
├── run.ps1             # Wrapper PowerShell d'invocation
├── run.py              # Wrapper Python d'invocation (optionnel)
└── tests/
    └── test_<skill-id>_skill.py  # Tests unitaires
```

---

## 5. Primitives M3 (5 primitives à définir)

| Primitive | ID | Type | Rôle | Capacités | Déclencheurs |
|-----------|-----|------|------|-----------|-------------|
| **M3 Driver** | `M3_DRIVER` | driver | Pilote les topologies M3, résolve les cibles CDP | `resolve_target`, `cdp_attach`, `cdp_execute_step`, `wal_seal`, `m3_branch_mapping` | `m3driver_cdp`, `m3tree_attach`, `cdp_procedural_step`, `wal_seal_cdp` |
| **M3 Loop** | `M3_LOOP` | loop | Boucles de feedback, gestion des cycles d'autopoïèse | `session_boot`, `session_closeout`, `wal_append`, `loop_repair` | `loop_session_boot_run`, `loop_session_closeout_run`, `loop_kiva_wal_append` |
| **M3 Branch** | `M3_BRANCH` | branch | Mapping branches M3 ↔ git | `m3_attach`, `m3_detach`, `branch_sync`, `branch_validate` | `m3_branch_attach`, `m3_branch_detach`, `branch_sync_request` |
| **M3 Tree** | `M3_TREE` | tree | Invariants de structure M3, détection de cycles | `acyclic_check`, `cycle_detection`, `structure_validate`, `tree_walk` | `m3_tree_validate`, `m3_tree_cycle_check`, `m3_tree_walk` |
| **M3 Synapse** | `M3_SYNAPSE` | synapse | Communication inter-nœuds M3, propagation des preuves | `propagate_proof`, `sync_wal`, `broadcast_event`, `synapse_health` | `m3_synapse_propagate`, `m3_synapse_sync`, `m3_synapse_broadcast` |

---

## 6. Règles RHAI (4 nouvelles règles M3 à ajouter aux 8 existantes)

| Règle | ID | Description | Sévérité | Vérification attendue |
|-------|-----|-------------|----------|----------------------|
| M3 Branch Validate | `RULE-M3-BRANCH-001` | Vérifier que toute opération d'écriture a un mapping branche M3 valide | critical | `target_id` CDP est mappé à une branche M3 dans `m3_branch_mapping` |
| M3 Loop Close | `RULE-M3-LOOP-002` | Vérifier que chaque session de boucle M3 est fermée proprement | high | Événement `kilo.session.close` publié sur WAZAA avant fermeture |
| M3 Synapse Propagate | `RULE-M3-SYNAPSE-003` | Vérifier que les preuves sont propagées via WAZAA avant fermeture de session | high | Preuve de propagation détectée dans `sync_wal` avant `kilo.session.close` |
| M3 Tree Acyclic | `RULE-M3-TREE-004` | Vérifier l'acyclicité du sous-graphe M3 causé par les opérations CDP | medium | Aucun cycle détecté dans les dépendances M3 causales |

### Règles existantes (8) — inchangées
| Règle | ID | Sévérité |
|-------|-----|----------|
| CDP Profil 2 | `RULE-CDP-001` | critical |
| Pas de profil temporaire | `RULE-AUTH-002` | critical |
| Préfixe [GOV] | `RULE-GOV-003` | high |
| Pas de force push | `RULE-NOFORCE-004` | high |
| Pas de binaires | `RULE-NOBINARY-005` | medium |
| Bail Swarm | `RULE-SWARM-006` | high |
| Pas de headless | `RULE-NOHEADLESS-007` | critical |
| Chemin explicite | `RULE-PATH-008` | medium |

---

## 7. Architecture du validateur amélioré

```
CLAWX-Validator/
├── Cargo.toml              -- Dépendances: rusqlite, rhai, serde, serde_json, clap
├── src/
│   ├── main.rs             -- Point d'entrée, parsing args, orchestration, code de sortie
│   ├── lib.rs              -- Bibliothèque publique (optionnel)
│   ├── dao.rs              -- Accès à la base DAX (dax_sot.db) : citizens, rules, m3_primitives, m3_branch_mapping, m3_loop_session
│   ├── validator.rs        -- Moteur de validation Rhai, injection de variables primitives
│   ├── reporter.rs         -- Rapport détaillé des violations (texte/JSON)
│   ├── rules/              -- Scripts .rhai (12 fichiers au total)
│   │   ├── mod.rs          -- Chargement des règles .rhai
│   │   ├── cdp_001.rhai    -- Règle CDP Profil 2
│   │   ├── auth_002.rhai   -- Règle pas de profil temporaire
│   │   ├── gov_003.rhai    -- Règle préfixe [GOV]
│   │   ├── noforce_004.rhai -- Règle pas de force push
│   │   ├── nobinary_005.rhai -- Règle pas de binaires
│   │   ├── swarm_006.rhai   -- Règle bail Swarm
│   │   ├── noheadless_007.rhai -- Règle pas de headless
│   │   ├── path_008.rhai    -- Règle chemin explicite
│   │   ├── m3-branch-001.rhai -- Règle mapping branche M3
│   │   ├── m3-loop-002.rhai   -- Règle fermeture boucle M3
│   │   ├── m3-synapse-003.rhai -- Règle propagation preuves
│   │   └── m3-tree-004.rhai   -- Règle acyclicité M3
│   └── m3/                 -- Intégration primitives M3
│       ├── mod.rs
│       ├── branch_mapper.rs  -- Vérification target_id ↔ branche M3
│       ├── loop_tracker.rs   -- Suivi sessions de boucle M3
│       └── synapse_checker.rs -- Vérification propagation preuves
└── config/
    └── invariants.json     -- Configuration des 12 règles avec sévérités
```

---

## 8. Interface CLI

```powershell
# Validation complète (25 vérifications)
clawx-validator --db D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db --verbose

# Validation d'un citoyen spécifique
clawx-validator --db dax_sot.db --citizen CLINE-DEV

# Validation d'une règle spécifique
clawx-validator --db dax_sot.db --rule RULE-M3-BRANCH-001

# Rapport détaillé (JSON)
clawx-validator --db dax_sot.db --format json --output report.json

# Codes de sortie :
#   0 = Toutes les invariantes respectées
#   1 = Au moins une invariante violée
#   2 = Erreur interne (base introuvable, erreur de compilation Rhai, etc.)
```

---

## 9. Intégration avec l'écosystème existant

| Intégration | Mécanisme |
|-------------|-----------|
| **Pre-commit hook** | Appeler `clawx-validator` avant tout commit sur les fichiers de gouvernance |
| **Pre-push hook** | Vérifier les invariantes avant `git push` |
| **Cycle fermé V3** | Appeler le validateur avant `kiva.ci.request` et `merge.request` |
| **WAZAA** | Publier un événement `clawx.validation.result` après chaque validation |
| **Citizens M3** | Appelés par `clawx-validator` pour vérifier les mappings M3 avant validation |

---

## 10. Tâches ordonnées

| ID | Tâche | Livrable | Preuve |
|----|-------|----------|--------|
| M3-T1 | Créer `dax_sot_schema.sql` avec tables `m3_primitives`, `m3_branch_mapping`, `m3_loop_session` | Fichier SQL mis à jour | Fichier créé, tables créées |
| M3-T2 | Recréer `dax_sot.db` avec les nouvelles tables et données initiales | Base de données peuplée | 25 vérifications possibles |
| M3-T3 | Créer citoyen `M3_DRIVER` dans `L3-CITIZENS/CITIZENS/citizens/` | CITIZEN.md, manifest.json, run.ps1, vex.yaml, tests/ | Répertoire créé |
| M3-T4 | Créer citoyen `M3_LOOP` dans `L3-CITIZENS/CITIZENS/citizens/` | idem | idem |
| M3-T5 | Créer citoyen `M3_BRANCH` dans `L3-CITIZENS/CITIZENS/citizens/` | idem | idem |
| M3-T6 | Créer citoyen `M3_TREE` dans `L3-CITIZENS/CITIZENS/citizens/` | idem | idem |
| M3-T7 | Créer citoyen `M3_SYNAPSE` dans `L3-CITIZENS/CITIZENS/citizens/` | idem | idem |
| M3-T8 | Créer citoyen `CDP_SESSION_MANAGER` dans `L3-CITIZENS/CITIZENS/citizens/` | idem | idem |
| M3-T9 | Créer skill `m3-driver-citizen` dans `L4-TOOLS/SKILLS/` | SKILL.md, wrapper, tests/ | Skill créé |
| M3-T10 | Créer skill `m3-loop-citizen` dans `L4-TOOLS/SKILLS/` | idem | idem |
| M3-T11 | Créer skill `m3-branch-citizen` dans `L4-TOOLS/SKILLS/` | idem | idem |
| M3-T12 | Créer skill `m3-tree-citizen` dans `L4-TOOLS/SKILLS/` | idem | idem |
| M3-T13 | Créer skill `m3-synapse-citizen` dans `L4-TOOLS/SKILLS/` | idem | idem |
| M3-T14 | Créer skill `cdp-session-manager-citizen` dans `L4-TOOLS/SKILLS/` | idem | idem |
| M3-T15 | Créer skill `clawx-validator-citizen` dans `L4-TOOLS/SKILLS/` | idem | idem |
| M3-T16 | Ajouter 4 règles RHAI (m3-branch-001, m3-loop-002, m3-synapse-003, m3-tree-004) | Fichiers .rhai créés | Règles testées |
| M3-T17 | Intégrer primitives M3 dans `validator.rs` (branch_mapper, loop_tracker, synapse_checker) | Code Rust mis à jour | Compilation OK |
| M3-T18 | Compiler et tester `cargo build --release` | Binaire `clawx-validator.exe` | Exécution sans erreur |
| M3-T19 | Exécuter le validateur : 25 vérifications passées, code 0 | Rapport de validation | Code de sortie 0 |
| M3-T20 | Tester une violation (modifier une règle dans DAX) | Retour code 1 avec détail | Code de sortie 1 |
| M3-T21 | Intégrer dans le cycle fermé V3 (pre-commit, pre-push) | Documentation + hooks | Intégration documentée |

---

## 11. Risques et atténuations

| Risque | Atténuation |
|--------|-------------|
| Rhai non disponible sur Z600 | Compiler statiquement avec `cargo build --release --target x86_64-pc-windows-msvc` |
| Base DAX verrouillée | Ouvrir en lecture seule (`?mode=ro` dans l'URL SQLite) |
| Règle obsolète | `invariants.json` permet de désactiver une règle sans modifier le code |
| Faux négatifs | Tests unitaires sur chaque règle `.rhai` avec données connues |
| Citizens M3 sans implémentation réelle | Les citoyens sont déclarés dans DAX ; l'implémentation effective peut venir plus tard |

---

## 12. Critères de sortie (Definition of Done)

- [ ] `dax_sot_schema.sql` mis à jour avec tables `m3_primitives`, `m3_branch_mapping`, `m3_loop_session`
- [ ] `dax_sot.db` recréé avec les nouvelles tables et données initiales
- [ ] 6 citoyens M3 créés et enregistrés dans `CITIZENS.yaml` + `REGISTRY.yaml`
- [ ] 7 skills citoyens créés et indexés dans `skills-index.json`
- [ ] 4 nouvelles règles RHAI fonctionnant (RULE-M3-BRANCH-001 à RULE-M3-TREE-004)
- [ ] 25 vérifications passées (21 existantes + 4 nouvelles M3)
- [ ] Code de sortie 0 sur la base DAX actuelle
- [ ] Rapport JSON généré en cas de violation
- [ ] Intégration documentée dans le cycle fermé V3

---

## 13. Livrables

- `dax_sot_schema.sql` (mis à jour avec tables M3)
- `dax_sot.db` (base de données peuplée)
- 6 citoyens M3 dans `L3-CITIZENS/CITIZENS/citizens/`
- 7 skills citoyens dans `L4-TOOLS/SKILLS/`
- 4 fichiers `.rhai` supplémentaires dans `CLAWX-Validator/src/rules/`
- `CLAWX-Validator/src/m3/` (branch_mapper.rs, loop_tracker.rs, synapse_checker.rs)
- `CLAWX-Validator/src/validator.rs` (mis à jour avec intégration M3)
- `CLAWX-Validator/src/main.rs` (mis à jour)
- `CLAWX-Validator/config/invariants.json` (mis à jour avec 12 règles)
- Rapport de test (25 vérifications passées)

---

Le plan est maintenant complet et prêt pour implémentation.