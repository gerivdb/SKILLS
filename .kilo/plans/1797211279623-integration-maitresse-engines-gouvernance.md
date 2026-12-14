# Plan magistral — Intégration moteur-causal et méta-cluster ENV2 à la gouvernance autopoïétique

**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797211279623-integration-maitresse-engines-gouvernance.md`
**Date** : 2026-12-14
**Statut** : Prêt pour implémentation (agent Act)

---

## 1. Contexte et vision

Ce plan unifie deux chantiers :
- **Chantier A** : intégration de LOOPX à la gouvernance autopoïétique (déjà implémenté, T1-T5 terminé — voir plan `1797208365860-integration-loopx-gouvernance-autopoietique.md`).
- **Chantier B** : extension de la gouvernance autopoïétique aux engines de causalité/curriculum/temporalité (LLUX, ROOTX, CURX, TIMX, Talex) et unification des schémas P2.

**Vision** : le méta-cluster ENV2 dispose d'une gouvernance autopoïétique cohérente sur tous ses engines — chaque engine a un `REPO.yaml` conforme (clé `repo`), est couvert par le gate `pre-mutation-identity-gate` en pre-commit/pre-push, est surveillé push-based par `identity-sync-citizen`, et déclare un citizen VEX dédié (stratum + role). Les deux schémas P2 sont unifiés et `stratum-index.json` régénéré.

---

## 2. Cartographie de référence (état du disque, mode Architect)

### 2.1 Les 9 engines (source : `ARCHITECTURE-META-ROADMAP-9-ENGINES.md`)

| Engine | Alias | Rôle | Phase | Dépôt |
|--------|-------|------|-------|-------|
| PATH_ENGINE | @KORX | Chemins et navigation dans l'essaim | Fondation | `L4-TOOLS\KORX` |
| REGISTRY_ENGINE | @BLO | Registre des dépôts et métadonnées | Phase 1 | ? |
| BOOT_ENGINE | @SESSION_BOOT | Séquence de démarrage des sessions | Phase 1 | ? |
| CONTEXT_ENGINE | @SESSION_BOOT | Contexte distribué ENV2 → RAGX | Phase 2 | ? |
| SNAPSHOT_ENGINE | @HOOKS | Capture état Git + hash Merkle | Phase 3 | ? |
| VALIDATION_ENGINE | @RSS | Portier de sécurité | Phase 3 | ? |
| DISPATCH_ENGINE | @TRIX / @CTULU | Routeur d'intentions structurées | Phase 4 | `L4-TOOLS\TRIX` / CTULU |
| **INFERENCE_ENGINE** | **@LLUX** | **Raisonnement causal transitif sur KG-L** | **Phase 5** | **`L3-CITIZENS\LLUX`** |
| VECTOR_ENGINE | @VDB / @TQL | Recherche sémantique locale (ChromaDB) | Phase 6 | ? |

Point d'entrée unique : `m3-cli.py` (snapshot, validation, dispatch, infer, vector, status) dans `GOVERNANCE-HUB`.

### 2.2 Engines de la famille « causalité / curriculum / temporalité » (similaires à ROOTX)

| Engine | Chemin | Strate | Rôle | Citizens VEX associés | REPO.yaml `repo` clé |
|--------|--------|--------|------|----------------------|----------------------|
| **ROOTX** | `L4-TOOLS\ROOTX` | L2-PLATFORM | Validation causale (causal confidence) | `RootxClient`, `CausalValidator` (VEX) | ❌ absent (risque blocage gate) |
| **CURX** | `L2-PLATFORM\CURX` | L2-PLATFORM | Curriculum Engine — apprentissage, drift_map, OUROBOROS supervisor | `CurxClient`, `CurriculumValidator` (VEX) | ✅ `gerivdb/CURX` |
| **TIMX** | `L4-TOOLS\SERVICES\TIMX` | — | Moteur d'inférence temporelle quadratique (équivalent RLM-243) | `timx-observer`, `timx-commit-watcher`, `timx-cdp-observer` (VEX) | ? |
| **Talex** | (narrative orchestrator) | — | Orchestrateur narratif (projection narrative) | `TalexNarrativeClient` (VEX) | ? |
| **LLUX** | `L3-CITIZENS\LLUX` | L3-CITIZENS | **INFERENCE_ENGINE** — raisonnement causal transitif, KG-L, Q243 | **aucun** (sous-représenté) | ❌ absent |

### 2.3 Schémas P2 détectés (à unifier)

- `L0-CANON/REPO-STANDARDS/repo-identity.schema.json`
- `GOVERNANCE-HUB/sot/repo-identity.schema.json`

---

## 3. Tâches atomiques (séquentielles)

### PHASE A — LOOPX (déjà implémenté, à conserver)

| Tâche | Élément | Statut | Preuve |
|-------|---------|--------|--------|
| A1 | `repo: gerivdb/LOOPX` dans `L3-CITIZENS\LOOPX\REPO.yaml` | ✅ Fait | Gate exit 0 |
| A2 | `stratum` + `role` dans `vex.yaml` (entrée LOOPX) | ✅ Fait | YAML valide, 195 citoyens |
| A3 | Guard 0 `pre-mutation-identity-gate` dans `.githooks/pre-commit` LOOPX | ✅ Fait | Syntaxe OK |
| A4 | Guard 5 identité dans `.githooks/pre-push` LOOPX | ✅ Fait | Invoque gate |
| A5 | LOOPX dans périmètre `identity-sync-citizen` | ✅ Fait | Passe OK, index régénéré |

### PHASE B — Moteurs de causalité (LLUX, ROOTX, CURX)

#### B0 — Préflight : vérifier l'existence des fichiers de référence
- `pre_mutation_identity_gate.py` existe
- `LLUX\REPO.yaml`, `ROOTX\REPO.yaml`, `CURX\REPO.yaml` existent
- `vex.yaml` existe
- `identity-sync-citizen` renforcé existe

#### B1 — Ajouter la clé `repo` aux REPO.yaml (prérequis du gate P2)
| Cible | Valeur à ajouter |
|-------|------------------|
| `L3-CITIZENS\LLUX\REPO.yaml` | `repo: gerivdb/LLUX` |
| `L4-TOOLS\ROOTX\REPO.yaml` | `repo: gerivdb/ROOTX` (si absent) |
| `L2-PLATFORM\CURX\REPO.yaml` | déjà présent (`gerivdb/CURX`) — vérifier |

Critère : `pre_mutation_identity_gate.py gate <fichier>` → exit 0 pour chacun.

#### B2 — Compléter les entrées dans vex.yaml (stratum + role)
| Entrée | stratum | role |
|--------|---------|------|
| LOOPX | L3-CITIZENS | citizen_loop_identity_guardian | ✅ fait |
| LLUX | L3-CITIZENS | citizen_llux_inference_engine |
| ROOTX | L2-PLATFORM | citizen_rootx_causal_validator |
| CURX | L2-PLATFORM | citizen_curx_curriculum_engine |
| TIMX | (à confirmer) | citizen_timx_temporal_engine |

Critère : YAML valide, chaque entrée contient `stratum` et `role`.

#### B3 — Créer un citizen VEX dédié à LLUX (INFERENCE_ENGINE)
- Chemin cible : `L3-CITIZENS\VEX\citizens\llux-citizen\`
- Fichiers : `llux_citizen.py`, `citizen.yaml`
- Rôle : citizen d'inférence causale (KG-L, Q243, reasoning transitif)
- Auto-enregistrement dans `vex.yaml` (stratum L3-CITIZENS, role citizen_llux_inference_engine)

Critère : citizen déclaré dans vex.yaml, fichier citoyen valide, test `--once` OK.

#### B4 — Brancher le gate dans `.githooks/pre-commit` de LLUX, ROOTX, CURX (en premier)
- Guard 0 `pre-mutation-identity-gate gate REPO.yaml` avant les checks internes existants
- Critère : commit avec REPO.yaml non conforme (stratum L999) rejeté (exit 1)

#### B5 — Ajouter Guard 5 identité dans `.githooks/pre-push` de LLUX, ROOTX, CURX
- Après Guard 4 (branch prefix), invoque le gate sur REPO.yaml
- Critère : push avec REPO.yaml non conforme bloqué (exit 1)

#### B6 — Déclarer chaque engine dans le périmètre de `identity-sync-citizen`
- watch-dir : `L3-CITIZENS\LLUX`, `L4-TOOLS\ROOTX`, `L2-PLATFORM\CURX`
- Critère : modification de REPO.yaml détectée → `index-drift-detector --repair` invoqué

### PHASE C — Unification et régénération

#### C1 — Unifier les deux schémas P2
- `L0-CANON/REPO-STANDARDS/repo-identity.schema.json`
- `GOVERNANCE-HUB/sot/repo-identity.schema.json`
- Critère : un seul schéma de référence, les deux chemins pointent vers le même contenu ou sont synchronisés

#### C2 — Régénérer `stratum-index.json`
- Via `generer-stratum-index.py` (déclenché par identity-sync-citizen ou manuel)
- Critère : `strate-guard --strict` → exit 0, `index-drift-detector` → exit 0, `stratum-enum-validator --all-index` → exit 0

---

## 4. Dépendances entre tâches

- B0 → aucune
- B1 → B0 (fichiers de référence)
- B2 → B1 (REPO.yaml conforme nécessaire avant déclaration VEX)
- B3 → B2 (LLUX déclaré dans vex avant citizen dédié)
- B4 → B1 (gate exige `repo` dans REPO.yaml)
- B5 → B1
- B6 → B1
- C1 → aucune (indépendant)
- C2 → B6 (index régénéré après que tous les REPO.yaml sont conformes)

---

## 5. Risques et atténuation

| Risque | Atténuation |
|--------|-------------|
| Pre-commit trop strict bloque des modifications légitimes | `--no-verify` avec dérogation documentée |
| `repo` manquant dans REPO.yaml → gate bloque le conforme | B1 ajoute `repo` avant B4/B5 |
| Boucle infinie identity-sync → drift-detector → modification → identity-sync | Déduplication par hash de fichier |
| Deux schémas P2 divergents | C1 unifie en une seule source de vérité |
| Modification des hooks casse la compatibilité BRGS (ROOTX/CURX) | Conserver Guards 1-4 intacts, ajouter Guard 5 en complément |

---

## 6. Preuves matérielles attendues (fin de plan)

- `LLUX\REPO.yaml` : `repo: gerivdb/LLUX` ajouté
- `ROOTX\REPO.yaml` : `repo: gerivdb/ROOTX` ajouté (si absent)
- `vex.yaml` : entrées LLUX, ROOTX, CURX avec `stratum` et `role`
- `L3-CITIZENS\VEX\citizens\llux-citizen\` : `llux_citizen.py` + `citizen.yaml` créés
- `.githooks/pre-commit` de LLUX/ROOTX/CURX : Guard 0 `pre-mutation-identity-gate` en premier
- `.githooks/pre-push` de LLUX/ROOTX/CURX : Guard 5 identité ajouté
- `identity-sync-citizen` : LLUX, ROOTX, CURX dans le périmètre surveillé
- Schémas P2 unifiés (un seul fichier de référence)
- `stratum-index.json` régénéré, `strate-guard --strict` exit 0
- Critères validés : gate conforme exit 0, gate non conforme (L999) exit 1, YAML vex valide

---

**Fin du plan.** Cet objet est prêt pour implémentation par un agent Act.
