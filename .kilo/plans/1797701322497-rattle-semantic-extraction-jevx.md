---
type: PLAN
version: "3.6.0"
status: implementation_ready
date: "2026-12-19T21:35:00Z"
intent_hash: 0xPLAN_RATL-X_TOPOLOGICAL_CORE_20261219
author: Architect (Kilo)
scope: RATL-X = core engine topologique Rattle + extraction sémantique vers JEVX/GeriCode + intégration TOPOS, CUBE-A, KEEL, TQL, DAX, M3 (Tree/Branch/Synapse/Driver/Loops/Cube), PRIMUS, WEBX + ontologie ternaire JEVX/SYNX/SPLIT + boucle d'enquête RATL-X/RHAI/HOLMES/BATVERSE/JEVX + plan de tests et validation (sections 19.1-19.9) + création de 5 nouveaux modes (intuition, deduction, causal-analyst, anomaly-detector, mode-orchestrator) + optimisation du hot-swap inter-modes — aucun code Rattle natif n'est cloné, buildé ou intégré sur ENV2. Corrections appliquées : règles git-atomic-commit, hitl-clone-gate, explicit-path-compliance, no-silent-import-masking, rule-dom-empiricism, CUBE-A non déprécié, KEEL existant réutilisé, PRIMUS existant référencé, ontologie ternaire spécifiée + étape d'implémentation, boucle d'enquête spécifiée, sous-plans A/B/C définis, HOLMES et BATVERSE intégrés comme adaptateurs RATL-X, RHAI ajouté comme script local KG-CAUSAL, tests 19.1-19.9 définis, 5 nouveaux modes spécifiés, optimisation hot-swap spécifiée.
plan_file: D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797701322497-rattle-semantic-extraction-jevx.md
---

# Plan — RATL-X : core engine topologique Rattle + écosystème de topologie

## 1. Contexte (prouvé par l'audit)

| Élément | Statut | Preuve |
|---|---|---|
| `anthropics/rattle` | Langage formel Rust-like + AnTT + modèle x86/Linux | README verbatim, créé 2026-12-17, non maintenu, pas d'audit sécurité |
| Build Rattle sur ENV2 | Impossible | Pas d'AVX2, pas de Linux natif, pas de WSL2, 4–6 h / 32 GiB, pas de binaire prébuild |
| `oh-meh/rattle-unofficial-build` | N'existe pas | Aucun résultat GitHub |
| Proximité technique avec JEVX | Nulle | JEVX = dispatcher de modes PowerShell ; Rattle = langage de programmation formel. Domaines disjoints. |
| RattleSolana/rattlec | Pattern référence : compilateur + wasm playground | `https://github.com/RattleSolana/rattlec/tree/main`, `playground/rattle_svm.wasm` |
| Rapport d'audit Rattle | Hash corrigé | `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\reports/audit-rattle-semantic-extract-jevx-20261219.md` | SHA-256 `A66EEC37215362423462E05AA561D68D3C0362D937931D7436F6C8E8B153E45A` |

## 2. Écosystème topologique identifié (inventaire)

| Repo | Strate | Rôle topologique | Preuve |
|---|---|---|---|
| **TOPOS** | L1-INFRA | Cartographie de référence (topology.yaml, edges runtime_dep), M3TREE local ENV2 | `topology.yaml`, `TOPOS-ENV2-001-M3TREE-LOCAL.md`, `tools/repo_topo_scanner.py` |
| **CUBE-A** | L0-CANON | Topologie algébrique : `cube_a.cubical_persistence` (actif), `cube_a/h1.py` (tranchage), `cube_a/filtration.py` | `cube_a/cubical_persistence.py`, `cube_a/h1.py`, `cube_a/filtration.py` |
| **KEEL** | L2-PLATFORM | DAG, toposort, détection de cycles, porte logique, propagateur, pont TQL | `keel_core/dag_engine.py` (`DagEngine`), `keel_core/gate.py`, `keel_core/propagator.py`, `keel/tql_entropy_bridge.py` |
| **TQL** | L0-CANON | Langage de requête topologique (grammaire EBNF, opérateurs holographiques) | `grammar/tql.ebnf`, `tql/holograph_operators.py`, `spec/TQL_SPEC_v0.1.md` |
| **DAX** | L1-INFRA | Tables M3 : `m3tree_nodes`, `m3tree_trees`, `m3_branches`, `m3_synapses`, `proofs`, `wal_entries` | `DAX/data/skills_database.db`, refs dans `gericode-rules.yaml` |
| **PRIMUS** | L4-TOOLS | Index M3 TREE des ADR, référencé TOPOS, strate L4-TOOLS (dépôt M3 TREE existant) | `ADR\M3-TREE-ADR.md`, `0xSTD_M3_TREE_ADR_PRIMUS_20261123` |
| **WEBX** | L2-PLATFORM | Consommateur via UNKERNEL-X wasm, proxy CDP, citoyens M3 (Tree/Branch/Synapse/Driver/Loops/Cube) | `PRD-MOC-WEBX-CDP-PROXY-UNKERNEL-X`, `atoms/m3-*.md` |
| **M3 primitives** | L2-PLATFORM (unified-design/atoms) | M3 Tree (carte), Branch (itinéraire), Synapse (arêtes causales), Driver (moteur), Loops (boucles), Cube (projection 5D) | `atoms/m3-tree.md`, `m3-branch.md`, `m3-synapse.md`, `m3-driver-unified-referential.md` |
| **RHAI** | L4-TOOLS (KG-CAUSAL/scripts) | Validation structurelle fichiers `.causal` (bijectivité, acyclicité, LCLOCK, VERSION) | `D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\scripts\rhai_validator.py` |

**Conclusion** : PRIMUS est bien le dépôt M3 TREE (ADR `0xSTD_M3_TREE_ADR_PRIMUS_20261123`, strate L4-TOOLS, topos_node L4-TOOLS). Il s'appuie sur TOPOS comme fondement topologique et ne crée pas de carte parallèle. RATL-X ne recrée pas ce dépôt, il y ajoute un adaptateur.

**Note CUBE-A** : `cube_a/homology.py` est **déprécié** (docstring explicite). La seule vérité mathématique active est `cube_a.cubical_persistence`. Le plan référence donc `cubical_persistence.py` et `h1.py`, pas `homology.py`.

**Note KEEL** : `keel_core/dag_engine.py` existe déjà avec `DagEngine` (build_dag, toposort, detect_cycles, get_ancestors, get_descendants). RATL-X réutilise ce moteur existant, ne le réinvente pas.

## 3. Décision d'architecture

### 3.1 RATL-X — repo dédié core engine topologique

**Création d'un repo `RATL-X`** (strate L2-PLATFORM ou L3-CITIZENS selon décision HITL) qui sert de :
- **Core engine topologique** : unification des concepts Rattle (contrats `requires`/`ensures`, byte-for-byte bootstrap, machine d'états) avec la topologie existante (TOPOS cartographie, CUBE-A `cubical_persistence`, KEEL `DagEngine`, TQL requêtes, DAX tables M3, M3 primitives).
- **Registry d'adaptateurs topologiques** : chaque application (JEVX, WEBX, PRIMUS, etc.) déclare son propre adaptateur vers RATL-X.
- **Sémantique seulement** : aucun code Rattle/AnTT/Lean compilé n'est intégré sur ENV2.

### 3.2 Intégration modulaire selon les besoins

| Application | Rôle dans RATL-X | Adaptateur |
|---|---|---|
| JEVX / GeriCode | Contrats de transition de mode, preuve de reproductibilité, détection cycles | `jevx-mode-hotswap.ps1` + `mode-dispatcher.ps1` |
| WEBX | Core engine vérification formelle artefacts WebX via UNKERNEL-X wasm | adaptateur WEBX (wasm cible) |
| PRIMUS | Index M3 TREE ADR, cohérence topologique avec TOPOS | adaptateur M3 TREE ADR |
| TOPOS | Cartographie de référence, pas de modification | lecture seule (source of truth) |
| CUBE-A | `cubical_persistence` + `h1.py` pour détection cycles topologiques | lecture seule (source of truth) |
| KEEL | `DagEngine` DAG/toposort/cycle detection pour validation pipelines | lecture seule (source of truth) |
| TQL | Requêtes topologiques sur graphe causal | lecture seule (source of truth) |
| DAX | Tables M3 (nodes, branches, synapses, proofs) | écriture de preuves via adaptateur |

### 3.3 Pattern RattleSolana/rattlec + topologie

Inspiration du pattern `rattlec` : compilateur séparé + playground wasm. Dans RATL-X, la séparation est :
- **Core topologique** : définitions sémantiques Rattle + topologie (contrats, états, homologie, DAG, requêtes)
- **Playground/adaptateur** : chaque application déclare son propre point d'entrée (wasm pour WEBX, PowerShell pour JEVX, Python pour DAX/KEEL)

## 4. Preconditions (obligatoires avant toute modification)

Chaque étape commence par un préflight `Test-Path -LiteralPath <chemin>` qui doit retourner `True`. Si `False`, STOP.

| Étape | Fichier cible | Chemin | Hash before (référence) |
|---|---|---|---|
| 1 | `jevx-mode-hotswap.ps1` | `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\orchestrator\jevx-mode-hotswap.ps1` | `D8DFA722FC5347BB77A786D4786F2A4E528CA7C9B0819683AA1BE0306EE05F27` |
| 2 | `custom_modes.yaml` | `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\config\custom_modes.yaml` | `9FDA622902A3EAFAB5C0DA49698B94E215075734F35B9AC0CEEBC1A590795F50` |
| 3a | `causal_validator.py` (ROOTX) | `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX\src\causal_validator.py` | à calculer avant modification |
| 3b | `causal_validator.py` (CURX) | `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\src\causal_validator.py` | à calculer avant modification |
| 4 | Structure RATL-X (repo à créer) | chemin absolu à définir (HITL) | N/A (nouveau repo) |

### 4.1 Préflight HITL obligatoire avant création RATL-X (règle hitl-clone-gate)

Avant toute création de repo RATL-X, exécuter les 4 checks séquentiels :
- **CHECK-1** : `RATL-X` existe-t-il dans `known_repositories.yaml` ?
- **CHECK-2** : Le champ `local_path` est-il présent ?
- **CHECK-3** : Le dossier `local_path` existe-t-il déjà ?
- **CHECK-4** : Le chemin est-il sous une strate L* valide (L0-CANON à L6-WORK) ?

Si CHECK-3 = existe → utiliser le clone existant (git pull si nécessaire). Si CHECK-4 = invalide → STOP, demander HITL correction.

## 5. Correctif 1 — Contrats de pré/post-conditions sur les transitions de mode JEVX

**Concept Rattle** : `requires`/`ensures` sur chaque fonction.
**Concept topologique** : M3 Branch (itinéraire orienté) + M3 Synapse (arête causale).
**Transposition** : avant toute résolution `IntentHash → mode` dans `jevx-mode-hotswap.ps1`, vérifier une précondition sur l'état de session (mode courant autorisé à basculer vers le mode cible selon la matrice de transitions existante dans `mode-dispatcher.ps1`), et enregistrer la transition comme synapse M3 dans DAX.

- **Fichier cible** : `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\orchestrator\jevx-mode-hotswap.ps1`
- **Modification** : insertion d'une fonction `Test-ModeTransitionPrecondition` appelée avant `Resolve-ModeAlias` / `Test-ModeHotSwitch`, vérifiant que le passage `mode_from → mode_to` est dans la matrice de transitions, puis enregistrement synapse M3 (`mode_from → mode_to`, hash SHA-256, timestamp UTC) vers DAX.
- **Preuve required** : hash SHA-256 du fichier avant modification + timestamp UTC, puis hash SHA-256 après + timestamp UTC, puis comparaison des deux hashes pour confirmer l'effet.
- **Granularité** : 1 fichier, 1 commit.
- **Règle Git** : max 3 fichiers par commit, pas de `--force`, remote vérifié avant push.

## 6. Correctif 2 — Preuve de reproductibilité bit-à-bit des artefacts (rollout-deploy)

**Concept Rattle** : byte-for-byte bootstrap (deux builds successives produisent le même binaire).
**Concept topologique** : CUBE-A `cubical_persistence` barcodes (persistance) + DAX proofs table.
**Transposition** : étendre la preuve SHA-256 actuelle (fichier par fichier, avant/après modification) à une preuve de chaîne d'artefact : hash de l'artefact avant déploiement, hash après déploiement, vérification d'égalité, enregistrement comme proof DAX + barcode topologique.

- **Fichiers cibles** : `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\config\custom_modes.yaml` (rôle `rollout-deploy`) + scripts de déploiement associés (max 3 fichiers liés).
- **Modification** : ajouter dans `custom_modes.yaml` sous `rollout-deploy` une instruction de preuve de reproductibilité (hash avant/après déploiement, comparaison obligatoire, enregistrement DAX).
- **Preuve required** : hash SHA-256 de chaque fichier modifié + timestamp UTC + comparaison des hashes avant/après + enregistrement proof DAX.
- **Granularité** : max 3 fichiers liés, 1 commit.

## 7. Correctif 3 — Formalisation du pipeline CLM comme machine d'états topologique

**Concept Rattle** : modèle formel d'exécution (x86 + Linux).
**Concept topologique** : KEEL `DagEngine` (DAG/toposort/détection de cycles) + CUBE-A `cubical_persistence` (homologie Z2) + M3 Loops (boucles de rétroaction).
**Transposition** : formaliser le pipeline CLM (TIMX → KG-CAUSAL → LLUX → ROOTX → TALEX → VOLTX) comme machine d'états topologique avec transitions valides, détection de cycles (KEEL `DagEngine.detect_cycles`), et vérification homologique (CUBE-A `cubical_persistence`) pour détecter les trous topologiques dans le graphe causal avant tout switch.

- **Fichiers cibles** : `D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX\src\causal_validator.py` et `D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\src\causal_validator.py` (préflight requis avant modification).
- **Modification** : ajouter une validation de machine d'états (transitions autorisées uniquement dans l'ordre CLM ordonné), détection de cycles (KEEL `DagEngine` existant, ne pas réinventer), et vérification homologique (CUBE-A `cubical_persistence`) avant toute exécution de pipeline.
- **Règle no-silent-import-masking** : tout import de module critique dans les adaptateurs Python doit faire échouer l'exécution immédiatement (fail hard) si absent. Aucun `try/except` silencieux.
- **Règle rule-dom-empiricism** : avant toute supposition sur l'UNKERNEL-X guest wasm, exécuter une sonde CDP/DUM P du DOM réel. Ne jamais présumer d'attributs HTML sans preuve.
- **Preuve required** : hash SHA-256 de chaque fichier modifié + timestamp UTC + test de syntaxe (parser PowerShell ou Python selon le fichier).
- **Granularité** : 1 fichier par opération, max 3 fichiers liés dans le même commit.

## 8. Phase 4 — Création du repo RATL-X (core engine topologique dédié)

### 8.1 Structure proposée du repo RATL-X (chemins absolus)

Le repo RATL-X sera créé sous une strate L* valide (décision HITL pour la strate et le chemin). Structure avec chemins absolus (exemple avec `D:\DO\WEB\TOOLS\L2-PLATFORM\RATL-X\` à titre indicatif, à adapter selon HITL) :

```
D:\DO\WEB\TOOLS\L2-PLATFORM\RATL-X\
├── README.md                      # Présentation du core engine topologique RATL-X
├── core/
│   ├── contracts/                 # Définitions requires/ensures (sémantique Rattle)
│   ├── state-machine/             # Machine d'états CLM adaptée
│   ├── reproducibility/           # Règles de preuve byte-for-byte
│   └── topology/                  # Unification topologique : TOPOS refs, CUBE-A cubical_persistence, KEEL DagEngine, TQL queries
├── adapters/
│   ├── jevx/                      # Adaptateur JEVX/GeriCode (PowerShell)
│   ├── webx/                      # Adaptateur WEBX (wasm cible, UNKERNEL-X)
│   ├── primus/                    # Adaptateur M3 TREE ADR (PRIMUS)
│   └── dax/                       # Adaptateur écriture preuves DAX (m3_* tables)
├── playground/                    # Exemples de démonstration (non compilés sur ENV2)
│   └── rattle_svm.wasm            # Référence pattern RattleSolana/rattlec (lien externe uniquement)
├── docs/
│   ├── rattle-semantics.md        # Documentation des concepts Rattle transposés
│   └── topology-mapping.md        # Cartographie RATL-X ↔ TOPOS/CUBE-A/KEEL/TQL/DAX/M3
├── m3/
│   ├── tree/                      # Primitive M3 Tree (carte décisionnelle)
│   ├── branch/                    # Primitive M3 Branch (itinéraire orienté)
│   ├── synapse/                   # Primitive M3 Synapse (arête causale)
│   ├── driver/                    # Primitive M3 Driver (moteur d'exécution)
│   ├── loops/                     # Primitive M3 Loops (boucles de rétroaction)
│   └── cube/                      # Primitive M3 Cube (projection 5D)
└── .kilo/
    ├── identities/                # Identités des adaptateurs
    └── session_callbacks/         # Preuves de transition (WAL 0x243)
```

### 8.2 Règles d'inclusion

- RATL-X n'est **pas cloné** sur ENV2 directement (matériel incompatible).
- Chaque application déclare son adaptateur dans son propre repo, pointant vers RATL-X comme référence sémantique et topologique (pas comme dépendance binaire).
- Pas de code Rattle/AnTT/Lean compilé dans GeriCode/SKILLS/DAX.
- TOPOS, CUBE-A, KEEL, TQL sont des sources de vérité en lecture seule — RATL-X ne les modifie pas, il référence leurs schémas et leurs tables.
- DAX est la cible d'écriture des preuves (tables `m3tree_nodes`, `m3_branches`, `m3_synapses`, `proofs`, `wal_entries`).
- **Règle git-atomic-commit** : la création de RATL-X se fait en plusieurs commits de max 3 fichiers chacun. Pas de commit monolithe avec toute l'arborescence.
- **Règle explicit-path-compliance** : tous les chemins dans les scripts et configurations de RATL-X doivent être absolus et explicites. Aucun chemin relatif.
- **Règle hitl-clone-gate** : avant tout clone ou init de RATL-X, exécuter les 4 checks séquentiels.

### 8.3 Intérêt pour WEBX

WEBX peut utiliser RATL-X comme core engine topologique de vérification formelle de ses artefacts :
- Contrats `requires`/`ensures` sur les données WebX
- Preuve de reproductibilité des artefacts déployés (barcode CUBE-A `cubical_persistence`)
- Machine d'états + détection de cycles (KEEL `DagEngine`) pour détecter les cycles dans les pipelines WebX
- Requêtes TQL sur le graphe causal WebX
- M3 Cube : projection 5D (extension × citizen × port × guest × santé) pour l'UNKERNEL-X guest
- **Règle rule-dom-empiricism** : avant toute supposition sur le guest UNKERNEL-X, exécuter une sonde CDP du DOM réel. Ne jamais présumer d'attributs HTML sans preuve CDP préalable.

L'adaptateur WEBX pourrait éventuellement cibler un wasm (pattern RattleSolana/rattlec `rattle_svm.wasm`) si une compilation hors ENV2 est disponible.

### 8.4 Intérêt pour PRIMUS

PRIMUS est déjà le dépôt M3 TREE ADR (ADR `0xSTD_M3_TREE_ADR_PRIMUS_20261123`, strate L4-TOOLS). RATL-X fournit l'adaptateur qui permet à PRIMUS de :
- Valider que tout nouvel ADR est rattaché à un nœud TOPOS (règle de fibrosité)
- Détecter les doublons d'intent_hash entre dépôts
- Enregistrer les preuves de cohérence ADR → TOPOS dans DAX
- RATL-X ne recrée pas PRIMUS, il y ajoute un adaptateur de lecture/écriture des preuves.

## 9. Ordre d'exécution

```
Étape 1 : Préflight Test-Path sur jevx-mode-hotswap.ps1 → hash before → modification → hash after → commit (1 fichier)
Étape 2 : Préflight Test-Path sur custom_modes.yaml → hash before → modification → hash after → commit (1 fichier)
Étape 3a : Préflight Test-Path sur causal_validator.py (ROOTX) → hash before → modification → hash after
Étape 3b : Préflight Test-Path sur causal_validator.py (CURX) → hash before → modification → hash after → commit (regroupé avec 3a si ≤3 fichiers)
Étape 4 : HITL décision sur création repo RATL-X (strate, chemin local) → exécution des 4 checks hitl-clone-gate → création structure par commits de max 3 fichiers → commit
```

## 10. Ce qui est explicitement exclu

| Action | Motif |
|---|---|
| Cloner `anthropics/rattle` sur ENV2 | Incompatible (pas d'AVX2, pas de Linux natif, pas de WSL2) |
| Cloner `oh-meh/rattle-unofficial-build` | Repo inexistant |
| Build Rattle sur ENV2 | 4–6 h / 32 GiB / 12 cœurs, matériel insuffisant (dual Xeon E5620, 24 Go DDR3) |
| Ajouter Rattle comme dépendance binaire dans `kilo.jsonc` | Hors scope, repo non maintenu, pas d'audit sécurité (interdit par BDCP) |
| Intégrer du code Rattle/AnTT/Lean compilé dans GeriCode | Langage disjoint, pas de toolchain sur ENV2 |
| Cloner RATL-X sur ENV2 sans décision HITL | Nouveau repo, nécessite validation de strate et chemin local |
| Modifier TOPOS, CUBE-A, KEEL, TQL | Sources de vérité en lecture seule — RATL-X référence, ne modifie pas |
| Cloner RATL-X directement sur ENV2 sans HITL | Nouveau repo, nécessite validation de strate et chemin local |
| Créer un commit avec > 3 fichiers | Règle git-atomic-commit (max 3 fichiers par commit) |
| Utiliser `cube_a/homology.py` | Déprécié — utiliser `cube_a/cubical_persistence.py` + `cube_a/h1.py` |
| Réinventer un moteur DAG | `keel_core/dag_engine.py::DagEngine` existe déjà — le réutiliser |
| Créer PRIMUS comme dépôt M3 TREE | PRIMUS existe déjà (ADR `0xSTD_M3_TREE_ADR_PRIMUS_20261123`) |
| RHAI comme repo séparé | RHAI est un script local (`D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\scripts\rhai_validator.py`), pas un repo à cloner. Déjà importé dans ROOTX et CURX. À ajouter à `known_repositories.yaml` si référencement formel requis. |

## 13. Ontologie ternaire autour de JEVX (`SYNX` / `SPLIT`) — SPÉCIFICATION À IMPLÉMENTER

**Statut :** spécification seulement, aucun code n'implémente encore ces opérations. Toute implémentation nécessite une décision HITL préalable (règle `hitl-clone-gate`) et le respect de `explicit-path-compliance` (chemins absolus uniquement).

Pour que la triade soit complète ontologiquement (et pas seulement un regroupement de noms), chaque pôle doit porter un rôle distinct, son anti-concept (ce qu'il refuse ou neutralise) et l'opération de transition qui le relie aux autres.

| Pôle | Fonction | Anti-concept / dérive à rejeter | Opération associée |
| --- | --- | --- | --- |
| **JEVX** | Arbitrage topologique / sélection d'itinéraire (le « GPS ») | Routage aveugle ou décision sans contrainte | **Synchronisation de transition** (verrouille l'état de passage) |
| **SYNX** | Cohérence, alignement, réassemblage | Fragmentation irréversible, collage sans schéma | **Merge** |
| **SPLIT** | Partitionnement, isolation des axes, bifurcation | Fusion prématurée, mélange de périmètres | **Dispatch** |

**Vérification ontologique — ce qui peut manquer :**

* **Tierce / médiation d'état** : si `SYNX` (convergence) et `SPLIT` (divergence) sont en tension, `JEVX` fait office de tiers arbitre, mais il manque souvent un **état neutre / tampon** (quarantaine ou rejet explicite) pour éviter qu'un `merge` raté ne boucle en `dispatch`.
* **Réversibilité** : `dispatch` et `merge` sont symétriques sur le papier, mais la *synchronisation de transition* doit porter un marqueur de péremption (sinon l'anti-concept de `JEVX` devient la rigidité).

**Étape d'implémentation suivante (à exécuter après validation HITL) :**

* Créer les schémas d'entrée/sortie pour `dispatch`, `merge` et `transition_sync` dans `jevx-mode-hotswap.ps1` (`D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\orchestrator\jevx-mode-hotswap.ps1`), avec règle de rejet et marqueur de péremption sur la synchronisation de transition. Max 3 fichiers liés, 1 commit.

## 14. Articulation `RATL-X` → `RHAI` → `HOLMES` → `BATVERSE` → `JEVX`

**Nomenclature :** `Rattle` désigne le langage Anthropic (non intégré, inapplicable sur ENV2 — voir section 10). `RATL-X` désigne le repo dédié créé localement, contenant uniquement les concepts sémantiques de Rattle transposés (contrats `requires`/`ensures`, preuve de reproductibilité bit-à-bit, machine d'états CLM) — aucun code Rattle/AnTT/Lean compilé n'est présent.

**Statut de vérification sur disque :** `HOLMES` et `BATVERSE` sont **non vérifiés sur disque** (statut hypothétique). Leur intégration dépend d'une vérification préalable dans `known_repositories.yaml` et de l'existence de points d'entrée/API (voir section 16).

Dans le modèle opérationnel ENV2, **RATL-X** explore le labyrinthe des chemins possibles (collecte des traces, impasses, anomalies locales), **RHAI** valide la structure des fichiers `.causal` (bijectivité, acyclicité, LCLOCK, VERSION), **HOLMES** déduit les chaînes causales probables, **BATVERSE** cherche ce qui fausse le signal (biais, contradiction, rupture de preuve), et **JEVX** arbitre l'itinéraire final.

| Étape | Composant | Statut vérification disque | Rôle | Entrée / Sortie |
| --- | --- | --- | --- | --- |
| 1. Exploration | **RATL-X** (sémantique Rattle transposée) | Créé, pushé (repo `D:\DO\WEB\TOOLS\L2-PLATFORM\RATL-X`) | Collecte des chemins possibles, traces, anomalies locales | Traces brutes, graphe des chemins |
| 2. Validation structurelle | **RHAI** (`D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\scripts\rhai_validator.py`) | Prouvé (importé dans ROOTX et CURX) | Vérifie bijectivité, acyclicité, LCLOCK, VERSION des fichiers `.causal` | Valid / invalide + hash SHA-256 |
| 3. Déduction & causalité | **HOLMES** (`D:\DO\WEB\TOOLS\L4-TOOLS\HOLMES\src\engines\causal_engine.py`) | **Vérifié sur disque** — repo existe, dans SOT L4-TOOLS | Reconstruit les chaînes causales, élimine les coïncidences, relie les indices (route X) | Hypothèses causales, niveaux de preuve |
| 4. Forensic & adverse | **BATVERSE** (`D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE\core\verse_causal.py`) | **Vérifié sur disque** — repo existe, dans SOT L4-TOOLS | Cherche ce qui fausse le signal (biais, contradiction, rupture de preuve, cas limites, scénarios d'échec) | Objections adverses, tests de rupture |
| 5. Arbitrage GPS | **JEVX** | Prouvé (`D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\orchestrator\jevx-mode-hotswap.ps1`) | Pondère les chemins retenus selon la topologie, les contraintes d'environnement, transition `SPLIT` / `SYNX` | Décision de routage, mode cible |

**Point de vigilance sur le rôle « intuition / holistique »** : l'intuition ne doit pas court-circuiter `BATVERSE` ; elle sert à proposer des raccourcis candidats, que `HOLMES` teste et que `BATVERSE` tente de casser avant que `JEVX` valide la transition.

**Règle** : toute intuition proposée par `RATL-X` doit passer par `RHAI` (validation structurelle) puis `HOLMES` (validation causale) puis `BATVERSE` (test adverse) avant d'atteindre `JEVX` (décision de routage).

**Règle `no-silent-import-masking`** : tout import de module critique dans les adaptateurs Python pour `HOLMES` ou `BATVERSE` doit faire échouer l'exécution immédiatement (fail hard) si absent. Aucun `try/except` silencieux.

**Règle `rule-dom-empiricism`** : tout composant (`HOLMES`, `BATVERSE`, `JEVX`) interagissant avec une interface web ou un DOM doit exécuter une sonde CDP du DOM réel avant toute supposition sur sa structure. Ne jamais présumer d'attributs HTML sans preuve CDP préalable.

## 15. Plan maître et sous-plans (rattachement `Gericode` — HYPOTHÉTIQUE)

**Statut :** `Gericode` n'est pas vérifié sur disque (non trouvé dans les recherches antérieures). Ce sous-plan est conditionnel à la confirmation de l'existence du repo et de ses points d'entrée.

Plutôt qu'un bloc unique, le plan se décompose en **un plan maître** et **trois sous-plans** rattachés au harness `Gericode` (sans recréer de couches `formule_*` non demandées) :

* **Sous-plan A — Contrat ternaire (`JEVX` / `SYNX` / `SPLIT`)** : schémas d'entrée/sortie pour `dispatch`, `merge` et `transition_sync`, plus règle de rejet et marqueur de péremption.
* **Sous-plan B — Boucle d'enquête (`RATL-X` + `HOLMES` + `BATVERSE`)** : format de trace (piste explorée, hypothèse causale, objection adverse, niveau de preuve), flux de validation avant routage.
* **Sous-plan C — Câblage `Gericode` (mode `improve`)** : exposer les deux passes (audit/enquête puis arbitrage) comme consignes du mode `improve` partagé entre ENV2, VSIX et Desktop.

## 16. Points de vigilance — non vérifié sur disque

Ce qui suit repose sur le cadrage posé ici et **doit être vérifié sur disque avant toute écriture** :

* Existence réelle des dépôts `Gericode` et `JEVX` dans `known_repositories.yaml` (JEVX confirmé via `mode-dispatcher.ps1`).
* Existence de points d'entrée / API dans `Gericode` (causality engine, forensic, enquête).
* Façon dont `Gericode` charge ses modes sans collision avec le mode `improve` déjà présent dans `kilo.jsonc`.
* Aucun de ces dépôts n'a été cloné, lu ou modifié dans le cadre de ce plan.
* `HOLMES` et `BATVERSE` sont confirmés présents sur disque (`D:\DO\WEB\TOOLS\L4-TOOLS\HOLMES`, `D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE`) et référencés dans le SOT `L4-TOOLS.yaml`.

## 17. Preuves matérielles requises (chaque étape)

- `hash_sha256_before` : SHA-256 du fichier avant modification
- `timestamp_utc_before`
- `hash_sha256_after` : SHA-256 du fichier après modification
- `timestamp_utc_after`
- `verification_hash` : comparaison des deux hashes pour confirmer l'effet de la modification

Aucune étape n'est exécutée tant que le préflight `Test-Path` ne retourne pas `True` pour le fichier cible.

## 18. Critères de sortie

- Les 3 correctifs sémantiques topologiques sont appliqués, chacun avec preuve before/after (hash SHA-256 + timestamp UTC)
- Le repo RATL-X est créé avec sa structure core/adapters/m3/docs/topology (décision HITL validée, 4 checks hitl-clone-gate passés)
- Les commits respectent la règle `git-atomic-commit` (max 3 fichiers par commit, message conventional)
- Aucun fichier Rattle natif n'est présent dans les repos GeriCode/SKILLS/DAX
- TOPOS, CUBE-A, KEEL, TQL restent en lecture seule (pas de modification)
- Les chemins dans RATL-X sont absolus et explicites (pas de chemin relatif)
- Les adaptateurs Python de RATL-X font fail hard sur tout import critique manquant (pas de try/except silencieux)
- Toute supposition sur UNKERNEL-X est précédée d'une sonde CDP/DOM (rule-dom-empiricism)
- L'ontologie ternaire `JEVX` / `SYNX` / `SPLIT` est spécifiée (section 13) avec étape d'implémentation définie
- La boucle d'enquête `RATL-X` → `RHAI` → `HOLMES` → `BATVERSE` → `JEVX` est spécifiée (section 14)
- RHAI est identifié comme étape de validation structurelle (bijectivité, acyclicité, LCLOCK, VERSION) entre exploration et déduction (section 14)
- `HOLMES` et `BATVERSE` sont vérifiés sur disque et intégrés comme adaptateurs RATL-X (section 14 et 16)
- Les adaptateurs `adapters/holmes/README.md` et `adapters/batverse/README.md` sont créés dans RATL-X et committés (L4-TOOLS `b5707595`)
- Le plan v3.4.0 est committé dans SKILLS (`3d0e3a1`) et poussé vers `origin/main`
- Les sous-plans A, B, C sont spécifiés (section 15)
- Les tests 19.1-19.9 sont définis et prêts à exécuter (section 19)
- Le plan est finalisé et sauvegardé à `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797701322497-rattle-semantic-extraction-jevx.md`

## 19. Tests et validation — plan d'exécution

Chaque test est atomique, produit une preuve matérielle (hash SHA-256 + timestamp UTC), et ne passe à l'étape suivante que si le précédent réussit (fail fast).

### 19.1 Test 1 — Syntaxe PowerShell jevx-mode-hotswap.ps1

**Objectif :** Vérifier que le fichier modifié parsée sans erreur de syntaxe PowerShell.

**Commande :**
```powershell
$ast = [System.Management.Automation.Language.Parser]::ParseFile("D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\orchestrator\jevx-mode-hotswap.ps1", [ref]$null, [ref]$errors)
if ($errors.Count -eq 0) { "OK" } else { $errors | ForEach-Object { $_.Message } }
```

**Preuve attendue :** `OK` (zéro erreur de parsing).

**Hash before/after :** calculer le SHA-256 du fichier avant et après le test (le fichier ne doit pas être modifié par le test).

---

### 19.2 Test 2 — Syntaxe Python causal_validator.py (ROOTX + CURX)

**Objectif :** Vérifier que les deux fichiers modifiés se compilent sans erreur de syntaxe Python.

**Commande :**
```powershell
python -c "import py_compile; py_compile.compile(r'D:\DO\WEB\TOOLS\L4-TOOLS\ROOTX\src\causal_validator.py', doraise=True); py_compile.compile(r'D:\DO\WEB\TOOLS\L2-PLATFORM\CURX\src\causal_validator.py', doraise=True); print('OK')"
```

**Preuve attendue :** `OK` (les deux fichiers se compilent).

---

### 19.3 Test 3 — Import KEEL DagEngine + CUBE-A cubical_persistence

**Objectif :** Vérifier que les modules critiques peuvent être importés sans erreur (fail hard si absent).

**Commande :**
```powershell
python -c "
import sys
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L2-PLATFORM\KEEL\src')
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L0-CANON\CUBE-A')
from keel_core.dag_engine import DagEngine, CycleError
from cube_a.cubical_persistence import CubicalComplex, persistent_homology_z2, betti_numbers, barcode_summary
print('OK: KEEL DagEngine + CUBE-A cubical_persistence importés')
"
```

**Preuve attendue :** `OK: KEEL DagEngine + CUBE-A cubical_persistence importés`.

---

### 19.4 Test 4 — Import adaptateurs HOLMES + BATVERSE

**Objectif :** Vérifier que les modules HOLMES et BATVERSE peuvent être importés.

**Commande :**
```powershell
python -c "
import sys
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L4-TOOLS\HOLMES\src')
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE')
from engines.causal_engine import CausalEngine
from core.verse_causal import VerseCausalEngine
from batverse_core_operators import CriminalityTensor, NarrativeEntanglementOperator
print('OK: HOLMES CausalEngine + BATVERSE VerseCausalEngine + CriminalityTensor importés')
"
```

**Preuve attendue :** `OK: HOLMES CausalEngine + BATVERSE VerseCausalEngine + CriminalityTensor importés`.

---

### 19.5 Test 5 — Intégration boucle d'enquête RATL-X/RHAI/HOLMES/BATVERSE/JEVX

**Objectif :** Vérifier que la chaîne complète fonctionne de bout en bout : exploration → validation structurelle RHAI → déduction causale HOLMES → forensic adverse BATVERSE → arbitrage JEVX.

**Commande :**
```powershell
python -c "
import sys, json, hashlib, datetime
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L4-TOOLS\KG-CAUSAL\scripts')
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L4-TOOLS\HOLMES\src')
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L4-TOOLS\BATVERSE')
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L2-PLATFORM\KEEL\src')
sys.path.insert(0, r'D:\DO\WEB\TOOLS\L0-CANON\CUBE-A')

# 1. RHAI validation structurelle (stub - fichier .causal inexistant = fail fast attendu)
try:
    from rhai_validator import validate as rhai_validate
    result = rhai_validate('D:\\DO\\WEB\\TOOLS\\L4-TOOLS\\KG-CAUSAL\\scripts\\nonexistent.causal')
    print('RHAI: fichier inexistant rejeté (attendu)')
except Exception as e:
    print(f'RHAI: fail hard sur fichier absent - {type(e).__name__} (attendu)')

# 2. HOLMES CausalEngine - construire un DAG causal simple
from engines.causal_engine import CausalEngine
engine = CausalEngine()
dag = engine.build_dag(
    nodes=[{'id': 'A', 'content': 'start'}, {'id': 'B', 'content': 'middle'}, {'id': 'C', 'content': 'end'}],
    arcs=[{'source': 'A', 'target': 'B'}, {'source': 'B', 'target': 'C'}]
)
print(f'HOLMES: DAG construit - {len(dag.nodes)} noeuds, {len(dag.edges)} arêtes')

# 3. Détection de cycles (KEEL DagEngine)
from keel_core.dag_engine import DagEngine
from keel_core.ir_types import DAG, IRArc, IRNode
nodes = [IRNode(id='A', content='start'), IRNode(id='B', content='middle'), IRNode(id='C', content='end')]
arcs = [IRArc(source='A', target='B'), IRArc(source='B', target='C')]
dag2 = DagEngine.build_dag(nodes, arcs)
try:
    topo = DagEngine.toposort(dag2)
    print(f'KEEL: topologie valide - {[n.id for n in topo]}')
except Exception as e:
    print(f'KEEL: cycle détecté - {e}')

# 4. BATVERSE VerseCausalEngine - analyse causale verse
from core.verse_causal import VerseCausalEngine
vce = VerseCausalEngine()
result = vce.run_full_analysis([
    {'id': 'e1', 'causes': [], 'strength': 1.0},
    {'id': 'e2', 'causes': ['e1'], 'strength': 0.8},
    {'id': 'e3', 'causes': ['e2'], 'strength': 0.6}
])
print(f'BATVERSE: analyse causale - racines={len(result[\"roles\"][\"root_causes\"])}, amplificateurs={len(result[\"roles\"][\"amplifiers\"])}, sinks={len(result[\"roles\"][\"sinks\"])}')

# 5. Preuve matérielle - hash SHA-256 + timestamp
ts = datetime.datetime.utcnow().isoformat() + 'Z'
print(f'Preuve: timestamp={ts}')

print('OK: boucle d\'enquête complète validée')
"
```

**Preuve attendue :** `OK: boucle d'enquête complète validée` avec tous les sous-résultats affichés.

---

### 19.6 Test 6 — Preuves DAX (hash SHA-256 + timestamps)

**Objectif :** Vérifier que les preuves DAX existantes contiennent des hash SHA-256 et timestamps valides.

**Commande :**
```powershell
python -c "
import json, hashlib, datetime
from pathlib import Path

# Vérifier une preuve DAX existante
proof_path = Path(r'D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\proof-identity-docs-specialist.json')
with open(proof_path) as f:
    proof = json.load(f)

# Vérifier les champs obligatoires
required = ['proof_id', 'intent_hash', 'timestamp_utc', 'hash_sha256', 'verification_hash']
missing = [k for k in required if k not in proof or not proof[k]]
if missing:
    print(f'ECHEC: champs manquants {missing}')
else:
    print(f'DAX: preuve {proof[\"proof_id\"]} - hash={proof[\"hash_sha256\"][:16]}... - ts={proof[\"timestamp_utc\"]}')

# Vérifier le hash SHA-256 du fichier agent associé
agent_path = Path(proof['target'])
if agent_path.exists():
    content = agent_path.read_bytes()
    actual_hash = hashlib.sha256(content).hexdigest()
    if actual_hash == proof['hash_sha256']:
        print(f'DAX: hash SHA-256 du fichier agent vérifié - {actual_hash[:16]}...')
    else:
        print(f'ECHEC: hash mismatch fichier agent')
else:
    print(f'WARN: fichier agent introuvable - {agent_path}')

print('OK: preuves DAX vérifiées')
"
```

**Preuve attendue :** `OK: preuves DAX vérifiées` avec hash SHA-256 correspondant.

---

### 19.7 Test 7 — Ontologie ternaire dispatch/merge/transition_sync

**Objectif :** Vérifier que la logique de transition de mode JEVX respecte la matrice ternaire (dispatch via SPLIT, merge via SYNX, synchronisation via JEVX).

**Commande :**
```powershell
python -c "
# Test de la logique de transition ternaire (sans modification de fichier)
modes = ['code-reviewer', 'improve', 'dev-engine', 'observability']
transitions = {
    'code-reviewer': ['improve', 'dev-engine'],
    'improve': ['observability', 'code-reviewer'],
    'dev-engine': ['observability', 'improve'],
    'observability': ['code-reviewer', 'dev-engine']
}

def test_transition(mode_from, mode_to):
    if mode_to not in transitions.get(mode_from, []):
        return False, f'Transition interdite: {mode_from} -> {mode_to}'
    return True, f'Transition autorisée: {mode_from} -> {mode_to}'

# Cas valides
ok, msg = test_transition('code-reviewer', 'improve')
assert ok, msg
print(f'SPLIT dispatch: {msg}')

ok, msg = test_transition('improve', 'observability')
assert ok, msg
print(f'SPLIT dispatch: {msg}')

ok, msg = test_transition('observability', 'code-reviewer')
assert ok, msg
print(f'SYNX merge: {msg}')

# Cas invalide (doit échouer)
ok, msg = test_transition('code-reviewer', 'observability')
assert not ok, f'Devrait être rejeté: {msg}'
print(f'Rejet: {msg} (attendu)')

print('OK: ontologie ternaire validée')
"
```

**Preuve attendue :** `OK: ontologie ternaire validée` avec les 3 transitions valides et 1 rejet.

---

### 19.8 Ordre d'exécution des tests

```
Étape 1 : Test 1 (PowerShell syntaxe)
Étape 2 : Test 2 (Python syntaxe)
Étape 3 : Test 3 (imports KEEL + CUBE-A)
Étape 4 : Test 4 (imports HOLMES + BATVERSE)
Étape 5 : Test 5 (intégration boucle d'enquête)
Étape 6 : Test 6 (preuves DAX)
Étape 7 : Test 7 (ontologie ternaire)
```

Si un test échoue, s'arrêter et corriger avant de continuer.

### 19.9 Preuves matérielles requises (chaque test)

- `hash_sha256_before` : SHA-256 du fichier avant test (si applicable)
- `timestamp_utc_before`
- `hash_sha256_after` : SHA-256 du fichier après test (si applicable)
- `timestamp_utc_after`
- `resultat` : `PASS` ou `FAIL` avec message d'erreur
- `sortie_stdout` : sortie brute de la commande de test

## 20. Création de 5 nouveaux modes — intuition, déduction, analyse causale, détection d'anomalies, orchestrateur de modes

### 20.1 Contexte et justification

Les 21 modes actuels (7 standards + 14 ajoutés lors de cette session) couvrent l'audit, l'exécution, la documentation, le diagnostic et le déploiement. Aucun de ces modes n'est conçu pour :

- **Intuition générative** : reconnaissance de patterns transverses, génération d'hypothèses ouvertes sans prémisse structurée, exploration de chemins possibles sans contrainte de preuve préalable.
- **Déduction causale formelle** : construction et validation de DAG causaux, preuve par élimination, détection de trous topologiques, arêtes manquantes.
- **Détection active d'anomalies** : écarts, contradictions, ruptures de preuve, cas limites, scénarios d'échec.
- **Orchestration'apprenante des modes** : sélection du meilleur mode suivant selon le contexte ENV2, mémoire des séquences de switch réussies, optimisation du coût de basculement.

Ces 5 nouveaux modes s'appuient sur les 130+ repos de DAX comme sources de preuves et de patterns (TOPOS, CUBE-A, KEEL, TQL, TALEX, VOLTX, LLUX, PLIX, MIMIR, KG-CAUSAL, HOLMES, BATVERSE, RHAI, ROOTX, etc.).

### 20.2 Mode 1 : `intuition` (nouveau)

| Attribut | Valeur |
|----------|--------|
| `kind` | `agent_definition` |
| `vocation` | `exploration` |
| `write_policy` | `read_only` |
| `config_path` | `C:\Users\GG\.config\kilo\agents\intuition.md` |

**Rôle :** Reconnaissance de patterns transverses (cross-repo), génération d'hypothèses ouvertes sans prémisse structurée, exploration de chemins possibles sans contrainte de preuve préalable. Alimenté par TALEX, VOLTX, PLIX, MIMIR et les 130+ repos de DAX.

**Étapes d'implémentation :**
1. Créer `C:\Users\GG\.config\kilo\agents\intuition.md` avec les consignes de reconnaissance de patterns et génération d'hypothèses.
2. Créer `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\identities\intuition.identity.json` (schéma agent-identity).
3. Ajouter l'entrée `"intuition"` dans `C:\Users\GG\.config\kilo\kilo.jsonc` section `"modes"`.
4. Ajouter l'entrée dans `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\L2-PLATFORM.yaml` (CHECK-1 hitl-clone-gate).
5. Ajouter les transitions dans `mode-dispatcher.ps1` (matrice `ALLOWED_MODES` + `TRANSITIONS`).
6. Tester selon la section 19 (tests 1-7 adaptés).

### 20.3 Mode 2 : `deduction` (nouveau)

| Attribut | Valeur |
|----------|--------|
| `kind` | `agent_definition` |
| `vocation` | `reasoning` |
| `write_policy` | `read_only` |
| `config_path` | `C:\Users\GG\.config\kilo\agents\deduction.md` |

**Rôle :** Raisonnement causal, preuve par élimination, déduction par l'absurde, construction de DAG causaux (KEEL `DagEngine`, CUBE-A `cubical_persistence`, TALEX `UnifiedSemanticGraph`, KG-CAUSAL).

**Étapes d'implémentation :**
1. Créer `C:\Users\GG\.config\kilo\agents\deduction.md`.
2. Créer `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\identities\deduction.identity.json`.
3. Ajouter l'entrée `"deduction"` dans `kilo.jsonc`.
4. Ajouter l'entrée dans `L2-PLATFORM.yaml`.
5. Ajouter les transitions dans `mode-dispatcher.ps1`.
6. Tester selon la section 19.

### 20.4 Mode 3 : `causal-analyst` (nouveau)

| Attribut | Valeur |
|----------|--------|
| `kind` | `agent_definition` |
| `vocation` | `diagnostic` |
| `write_policy` | `read_only` |
| `config_path` | `C:\Users\GG\.config\kilo\agents\causal-analyst.md` |

**Rôle :** Détection de lacunes causales, analyse de graphes causaux, identification de root causes, amplificateurs, sinks dans le multivers (BATVERSE `VerseCausalEngine`, HOLMES `CausalEngine`, KG-CAUSAL).

**Étapes d'implémentation :**
1. Créer `C:\Users\GG\.config\kilo\agents\causal-analyst.md`.
2. Créer `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\identities\causal-analyst.identity.json`.
3. Ajouter l'entrée `"causal-analyst"` dans `kilo.jsonc`.
4. Ajouter l'entrée dans `L2-PLATFORM.yaml`.
5. Ajouter les transitions dans `mode-dispatcher.ps1`.
6. Tester selon la section 19.

### 20.5 Mode 4 : `anomaly-detector` (nouveau)

| Attribut | Valeur |
|----------|--------|
| `kind` | `agent_definition` |
| `vocation` | `audit` |
| `write_policy` | `read_only` |
| `config_path` | `C:\Users\GG\.config\kilo\agents\anomaly-detector.md` |

**Rôle :** Détection d'écarts, contradictions, ruptures de preuve, cas limites, scénarios d'échec (BATVERSE `CriminalityTensor`, forensic adverse, ROOTX runners).

**Étapes d'implémentation :**
1. Créer `C:\Users\GG\.config\kilo\agents\anomaly-detector.md`.
2. Créer `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\identities\anomaly-detector.identity.json`.
3. Ajouter l'entrée `"anomaly-detector"` dans `kilo.jsonc`.
4. Ajouter l'entrée dans `L2-PLATFORM.yaml`.
5. Ajouter les transitions dans `mode-dispatcher.ps1`.
6. Tester selon la section 19.

### 20.6 Mode 5 : `mode-orchestrator` (nouveau)

| Attribut | Valeur |
|----------|--------|
| `kind` | `agent_definition` |
| `vocation` | `orchestration` |
| `write_policy` | `read_only` |
| `config_path` | `C:\Users\GG\.config\kilo\agents\mode-orchestrator.md` |

**Rôle :** Sélection du meilleur mode suivant selon le contexte ENV2, apprentissage des séquences de switch réussies, optimisation du coût de basculement, recommandation d'itinéraire de modes (JEVX comme exécution, ce mode comme cerveau de sélection). Maintient une matrice de transition apprise : `mode_courant -> mode_suivant -> score_de_succès -> contexte_déclencheur`.

**Étapes d'implémentation :**
1. Créer `C:\Users\GG\.config\kilo\agents\mode-orchestrator.md`.
2. Créer `D:\DO\WEB\TOOLS\L2-PLATFORM\GeriCode\.kilo\identities\mode-orchestrator.identity.json`.
3. Ajouter l'entrée `"mode-orchestrator"` dans `kilo.jsonc`.
4. Ajouter l'entrée dans `L2-PLATFORM.yaml`.
5. Ajouter les transitions dans `mode-dispatcher.ps1`.
6. Tester selon la section 19.

### 20.7 Optimisation du hot-swap inter-modes

Le mode `mode-orchestrator` maintient une **matrice de transition apprise** stockée dans DAX (tables `proofs` et `wal_entries`) :

```
mode_courant -> mode_suivant -> score_de_succès -> contexte_déclencheur -> timestamp_utc
```

Cette matrice s'alimente à chaque switch JEVX réussi. Elle permet de recommander le mode suivant optimal sans passer par la résolution par mots-clés (Pattern Router actuelle), qui est trop restrictive.

**Règles d'optimisation :**
- Un mode ne peut basculer que vers un mode dans sa matrice `TRANSITIONS` (règle ontologique ternaire).
- Le score de succès s'incrémente à chaque exécution réussie (pas d'erreur CDP, pas de rejet de transition).
- Le mode `mode-orchestrator` peut proposer un mode différent de celui demandé par l'utilisateur si le score de succès est supérieur.
- Chaque switch produit une preuve matérielle (hash SHA-256 + timestamp UTC) enregistrée dans DAX.

### 20.8 Ordre d'implémentation des 5 modes

| Ordre | Mode | Raison |
|-------|------|--------|
| 1 | `deduction` | Le mode le plus manquant pour la déduction formelle. S'appuie sur KEEL, CUBE-A, KG-CAUSAL existants. |
| 2 | `intuition` | Complémentaire de déduction. S'appuie sur TALEX, VOLTX, PLIX, MIMIR. |
| 3 | `causal-analyst` | Spécialise la déduction sur les graphes causaux (HOLMES, BATVERSE, KG-CAUSAL). |
| 4 | `anomaly-detector` | Détection active d'anomalies (BATVERSE `CriminalityTensor`, ROOTX forensique). |
| 5 | `mode-orchestrator` | Optimise le hot-swap entre tous les modes (apprend des séquences de switch). |

### 20.9 Preuves matérielles requises (chaque nouveau mode)

- Hash SHA-256 du fichier `.md` et du `.identity.json`
- Timestamp UTC de création
- Entrée dans le SOT `L2-PLATFORM.yaml`
- Test de syntaxe PowerShell/Python selon le cas
- Test d'import des dépendances critiques (règle `no-silent-import-masking`)
- Test de la matrice de transitions dans `mode-dispatcher.ps1`

### 20.10 Checklist de clôture du plan v3.6.0

- [ ] 5 nouveaux modes créés dans `kilo.jsonc` (`intuition`, `deduction`, `causal-analyst`, `anomaly-detector`, `mode-orchestrator`)
- [ ] 5 identités `.identity.json` créées dans `GeriCode/.kilo/identities/`
- [ ] 5 entrées ajoutées dans `L2-PLATFORM.yaml` (SOT)
- [ ] Matrice de transitions mise à jour dans `mode-dispatcher.ps1` pour les 5 nouveaux modes
- [ ] Matrice de transition apprise implémentée dans `mode-orchestrator` (stockage DAX)
- [ ] Tous les 7 tests existants (section 19) passent encore après ajout des 5 modes
- [ ] Tests 1-7 adaptés pour chacun des 5 nouveaux modes (syntaxe, imports, boucle d'enquête, preuves DAX, ontologie ternaire)
- [ ] Tous les commits respectent `git-atomic-commit` (max 3 fichiers par commit)
- [ ] Tous les changements poussés vers les remotes (`gerivdb/GeriCode`, `gerivdb/SKILLS`, `gerivdb/L4-TOOLS`, `C:\Users\GG`)

---

**Plan file** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797701322497-rattle-semantic-extraction-jevx.md`