# Plan d'Architecture Méta-Ingénierie RHAI — Breakthrough ENV2/ENV3

**Statut :** draft (prêt pour implémentation)  
**Date :** 2026-12-12  
**IntentHash :** 0xRHAI_META_ARCH_BREAKTHROUGH_20261212  
**Repository cibles :** unified-design (L2-PLATFORM, L1-INFRA), VEX (L3-CITIZENS), GOVERNANCE-HUB (L0-CANON)

---

## Vision Breakthrough : RHAI comme Cœur de Prouvabilité Système

L'intégration RHAI ne doit pas être un simple atome M3 de plus. Elle doit devenir la **couche de preuve formelle souveraine** qui irrigue tout le métacluster ENV2/ENV3. L'architecture breakthrough repose sur 5 couches interdépendantes, du noyau Rust/Rhai jusqu'aux daemons Python, en passant par la méta-conception unifiée.

### Le principe architectural

> **Chaque daemon, chaque branche, chaque décision dans ENV2/ENV3 doit être prouvable par RHAI avant d'être exécutable.**

RHAI n'est pas un outil périphérique : c'est le **filtre de vérité** qui valide les invariants système à la frontière entre l'intention (N+1/N+2) et l'exécution (N+3).

---

## Les 5 Couches de l'Architecture RHAI

### Couche 0 — Noyau de Preuve Formelle (Rust/Rhai)
**Rôle :** Moteur sandboxé qui exécute les règles d'invariants et produit des preuves cryptographiques.

Composants :
- `dax-rule-validator` (Rust) — validateur Rhai existant, mis à jour avec `--context`
- `std_m3.rhai` — bibliothèque standard des invariants M3
- Règles `.rhai` individuelles (`RULE-M3-BRANCH-001.rhai`, etc.)
- WAL reference : `0x243`

Contrat : `max_operations: 1000`, sandbox strict, sortie JSON avec `passed`, `decision_log`, `hash_sha256`, `timestamp_utc`.

### Couche 1 — Pont Python/Rhai (ENV2 Daemons)
**Rôle :** Exposer la preuve formelle Rust/Rhai aux daemons Python de ENV2.

Composants :
- `py_rhai_bridge.py` — wrapper Python existant (`validate_invariant()`, `require_invariant()`)
- CLI : `--rule`, `--citizen`, `--context`, `--validator`, `--dax-db`, `--rules-dir`, `--timeout`
- Intégration pilote : `M3_DRIVER` (`resolve_target`, `update_branch`)

Contrat : fail hard si validateur introuvable (exit 2), timeout configurable, preuve sur chaque résultat.

### Couche 2 — Métta-Conception Unifiée (unified-design)
**Rôle :** Déclarer RHAI comme capacité M3 de première classe dans l'architecture méta.

Fichiers concernés :
- `L2-PLATFORM/unified-design/atoms/m3-rhai-proof.md` — atome d'ingénierie RHAI
- `L1-INFRA/LLM-REPO/unified-design/meta-design.yaml` — entrée `rhai` dans section `m3:`
- `L1-INFRA/LLM-REPO/unified-design/atoms/m3-rhai-prover.atom.yaml` — atome YAML capacité RHAI
- `L2-PLATFORM/unified-design/scripts/gate_metacohherence.py` — étendre à 20 primitives

### Couche 3 — Coordination VEX (Daemons Résidents)
**Rôle :** Déclarer le validateur RHAI comme citizen résident avec cycle de vie géré.

Fichiers concernés :
- `L3-CITIZENS/VEX/vex.yaml` — citizen `rhai-prover` avec daemon, lock_file, log_file, health_check

### Couche 4 — Gouvernance et ADR (L0-CANON)
**Rôle :** Backing décisionnel et traçabilité de l'architecture RHAI.

Fichiers concernés :
- `GOVERNANCE-HUB/ADR/ADR-RHAI-META-ARCHITECTURE-20261212.md` — ADR backing l'intégration
- Mise à jour des atomes M3 dépendants (m3-driver, m3-api, m3-routine) pour référencer RHAI

---

## Fichiers à Créer (5 fichiers)

| # | Chemin | Type | Rôle |
|---|--------|------|------|
| 1 | `D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design\atoms\m3-rhai-proof.md` | Atome M3 | Primitive d'ingénierie preuve formelle RHAI |
| 2 | `D:\DO\WEB\TOOLS\L1-INFRA\LLM-REPO\unified-design\atoms\m3-rhai-prover.atom.yaml` | Atome YAML | Capacité RHAI dans l'inférence triad |
| 3 | `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` (modif) | Citizen VEX | Déclaration citizen `rhai-prover` |
| 4 | `D:\DO\WEB\TOOLS\L1-INFRA\LLM-REPO\unified-design\meta-design.yaml` (modif) | Méta-design | Entrée `rhai` dans section `m3:` |
| 5 | `D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design\scripts\gate_metacohherence.py` (modif) | Gate | 20 primitives M3 attendues |

## Fichiers à Modifier (6 fichiers)

| # | Chemin | Modification |
|---|--------|--------------|
| 6 | `D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design\atoms\m3-driver-unified-referential.md` | Ajouter RHAI dans synapses N+1 (couche preuve) |
| 7 | `D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design\atoms\m3-api.md` | Ajouter endpoint de validation RHAI |
| 8 | `D:\DO\WEB\TOOLS\L2-PLATFORM\unified-design\atoms\m3-routine.md` | Ajouter type "Routine de validation formelle RHAI" |
| 9 | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\dax-rule-validator\py_rhai_bridge.py` | Déjà créé — documenter l'interface dans le plan |
| 10 | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\citizen-m3driver\m3driver.py` | Déjà modifié — documenter l'intégration |
| 11 | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\ADR\ADR-RHAI-META-ARCHITECTURE-20261212.md` | ADR backing (à créer) |

## IntentHash à Affecter

| Élément | IntentHash |
|---------|------------|
| Atome m3-rhai-proof.md | `0xATOM_M3_RHAI_PROOF_20261212` |
| Atome YAML m3-rhai-prover | `0xATOM_M3_RHAI_PROVER_20261212` |
| Citizen VEX rhai-prover | `0xCITIZEN_RHAI_PROVER_20261212` |
| Entrée meta-design rhai | `0xMETA_DESIGN_RHAI_20261212` |
| ADR backing | `0xADR_RHAI_META_ARCH_20261212` |
| Plan breakthrough | `0xRHAI_META_ARCH_BREAKTHROUGH_20261212` |

---

## Plan de Migration et Validation

### Phase 1 — Création des artefacts unifié-design (blocage gate)
1. Créer `m3-rhai-proof.md` (atome M3, stratum L2-PLATFORM, WAL 0x243)
2. Créer `m3-rhai-prover.atom.yaml` (capacité RHAI, params engine/rhai/sandbox)
3. Ajouter `rhai` dans `meta-design.yaml` section `m3:`
4. Ajouter `"rhai": "m3-rhai-proof"` dans `gate_metacohherence.py` M3_PRIMITIVES_MAP
5. Exécuter `gate_metacohherence.py` → doit passer à 20 primitives, exit 0

### Phase 2 — Coordination VEX
6. Ajouter citizen `rhai-prover` dans `vex.yaml` (daemon validateur Rust, lock_file, log_file, health_check, window visible:false)
7. Vérifier que le health_check pointe vers `dax-rule-validator` ou un endpoint de santé RHAI

### Phase 3 — Gouvernance et dépendances
8. Créer ADR `ADR-RHAI-META-ARCHITECTURE-20261212.md` (status: accepted, IntentHash 0xADR_RHAI_META_ARCH_20261212)
9. Mettre à jour `m3-driver-unified-referential.md` : RHAI dans synapses (N+1 preuve)
10. Mettre à jour `m3-api.md` : endpoint `/validate/rhai` 
11. Mettre à jour `m3-routine.md` : routine de validation formelle RHAI

### Phase 4 — Preuve d'exécution machine
12. Tester `gate_metacohherence.py` → exit 0, 20 primitives
13. Tester le citizen `rhai-prover` via VEX → health_check OK
14. Tester le pont Python/Rhai depuis un daemon Python tiers (au-delà de M3_DRIVER)

---

## Règles de Gouvernance à Respecter

- **ADR Governance Gate** : l'ajout de RHAI comme capacité M3 est une décision d'impact transverse → ADR backing requis (créer si absent)
- **Zero Manual Proper Name** : noms depuis `known_repositories.yaml` et frontmatter existants uniquement
- **Explicit Path Compliance** : chemins absolus, pas de substitution par défaut
- **Shell-Only / Win32 Hidden Window** : lancement validateur Rust via `pythonw` ou `-WindowStyle Hidden`
- **No Silent Import Masking** : bridge Python fail hard si validateur introuvable (déjà implémenté)
- **Git Atomic Commit** : un commit par livrable atomique (max 3 fichiers par commit)
- **No Double Charge** : ne pas demander confirmation pour des cibles déjà désignées

---

## Critères de Réussite (Definition of Done)

- [ ] `gate_metacohherence.py` retourne exit 0 avec 20 primitives M3 (incluant `m3-rhai-proof`)
- [ ] `m3-rhai-proof.md` présent dans `L2-PLATFORM/unified-design/atoms/` avec frontmatter valide
- [ ] `meta-design.yaml` déclare `rhai` dans section `m3:` avec source pointant vers l'atome
- [ ] `vex.yaml` déclare citizen `rhai-prover` avec health_check fonctionnel
- [ ] ADR `ADR-RHAI-META-ARCHITECTURE-20261212.md` créé avec status accepted
- [ ] Preuve d'exécution machine : test pont Python/Rhai depuis un daemon tiers (exit 0 / exit 2 cas d'erreur)
- [ ] Deux dépôts poussés : `unified-design` (ou LLM-REPO) et `VEX` (ou citizen-m3driver si applicable)

---

## Livrables du Plan

1. **Architecture 5 couches** RHAI documentée dans ce plan
2. **5 fichiers à créer** + **6 fichiers à modifier** spécifiés avec chemins exacts
3. **IntentHash** pour chaque artefact
4. **Plan de migration 4 phases** avec critères de réussite mesurables
5. **Règles de gouvernance** applicables à chaque étape

---

**Plan prêt pour implémentation.** L'agent code peut exécuter ce plan de manière itérative, phase par phase, en respectant les règles de gouvernance et les IntentHash définis.
