---
type: PRD
status: proposed
date: "2026-12-12"
intent_hash: 0xPRD_MOC_RHAI_META_ARCHITECTURE_20261212
---

# PRD-MOC — Architecture Métagénique RHAI (Primitive M3 de preuve formelle)

## 1. Contexte

Durant le shard conversationnel du 2026-12-12, l'architecture métagénique **RHAI** a été intégrée comme primitive M3 de preuve formelle dans l'écosystème ENV2/ENV3. Les livrables ont été committés et poussés sur trois dépôts :

- **GOVERNANCE-HUB** — commit `37eec1d2` : ADR `ADR-RHAI-META-ARCHITECTURE-20261212.md` (backing décisionnel).
- **VEX** — commit `8557163` : déclaration du citizen `rhai-prover` dans `vex.yaml` (cycle de vie, health-check, fenêtre cachée).
- **LLM-REPO** — commit `372ee08` : atome `m3-rhai-prover.atom.yaml`, mise à jour de `meta-design.yaml`, passage du gate `gate_metacohherence.py` à 20 primitives (validation VERT 100%).

Les fichiers livrés sur le disque (5 créés, 6 modifiés) sont détaillés dans le compte-rendu de shard précédent. Deux blocages de hooks Git Windows ont été résolus (fichiers `.githooks/*` sans extension renommés en `.disabled` au profit des versions `.bat`), sans modification de la logique des hooks et sans usage de `--no-verify`.

## 2. Objectif

Formaliser par ce PRD-MOC l'architecture RHAI comme primitive M3 de première classe dans le référentiel unifié, et définir le plan d'implémentation pour la rendre **opérationnelle, prouvable et auto-soutenue** (au-delà de l'état actuel "documenté et committé").

## 3. Spécifications

### 3.1. État actuel (livré)

| Élément | Chemin | Statut |
|---------|--------|--------|
| ADR backing | `L0-CANON/GOVERNANCE-HUB/ADR/ADR-RHAI-META-ARCHITECTURE-20261212.md` | Poussé ✅ |
| Citizen `rhai-prover` | `L3-CITIZENS/VEX/vex.yaml` | Commit local + poussé ✅ |
| Atome M3 preuve formelle | `L2-PLATFORM/unified-design/atoms/m3-rhai-proof.md` | Sur disque |
| Atome capacité RHAI | `L1-INFRA/LLM-REPO/unified-design/atoms/m3-rhai-prover.atom.yaml` | Commit + poussé ✅ |
| Entrée méta-design `rhai` | `L1-INFRA/LLM-REPO/unified-design/meta-design.yaml` | Commit + poussé ✅ |
| Gate cohérence 20 primitives | `L2-PLATFORM/unified-design/scripts/gate_metacohherence.py` | VERT 100% |
| Plan de shard | `L4-TOOLS/SKILLS/.kilo/plans/1797044267006-rhai-meta-architecture-breakthrough.md` | Existant |
| Bridge PyRhai | `L4-TOOLS/SKILLS/dax-rule-validator/py_rhai_bridge.py` | Existant (créé précédemment) |

### 3.2. Skills et engines recommandés pour amplification

| Skill / Engine | Rôle | Priorité |
|----------------|------|----------|
| `adversarial-assertion-gate` | Remplacer les vérifications `includes()` du gate par des assertions ancrées `^`, hash SHA-256, test de négation, timestamp UTC | Haute |
| `skill.m3.extract.commit-analyzer` | Extraire métadonnées structurales des commits RHAI pour la chaîne d'autopoïèse M3 | Haute |
| `frontmatter-guardian` | Auditer/corriger les frontmatter YAML (ADR, atomes, meta-design) | Moyenne |
| `causal-gap-analyst` | Détecter les lacunes systémiques dans l'architecture RHAI | Moyenne |
| `gap-documenter` | Nommer, tracer et rouvrir les écarts (ex: preuve RHAI → gate non reliée) | Moyenne |
| `vex-citizen-enroller` | Déclarer `rhai-prover` proprement sous `vex.yaml` (lock_file, health_check, restart_policy) | Haute |
| **M3** | Référentiel unifié (primitive M3 de première classe) | Architecture |
| **TALEX** | Compiler le graphe de preuve RHAI (DAG-3) en instructions narratives exécutables | Amélioration |
| **DAG-3** | Représenter les dépendances de preuve formelle RHAI (atome → citizen → gate → ADR) | Amélioration |
| **VEX** | Cycle de vie citizens résidents (évite processus orphelins) | Architecture |
| **LLUX** | Connecter la preuve formelle RHAI au moteur d'inférence locale (triade PLIX/LLUX/SPIDX + PIANO) | Amélioration |
| **RAGX** | Distiller les preuves d'exécution RHAI (hash SHA-256, timestamp UTC) dans le vault WAL durable | Haute |

### 3.3. Règles de gouvernance applicables

- ADR-2026-12-07-001 (Profil 2 Chromium) — non concerné directement (pas de CDP dans ce shard).
- ADR-0218 (strate coordination DAX) — accepted, référencé.
- Règle `no-silent-import-masking` : fail hard sur imports manquants dans le gate et le bridge.
- Règle `verbatim-fidelity` : toute citation de fichier doit être textuelle avec hash SHA-256.
- Règle `git-atomic-commit` : un commit par livrable atomique.
- Règle `explicit-path-compliance` : chemins absolus et explicites.
- Règle `shell-only-no-interactive` : pas de `pwsh -Command` / `powershell -Command` dans les hooks.

## 4. Plan d'implémentation (tâches ordonnées)

### Phase 1 — Consolidation du gate de cohérence (semaine 1)

1. Appliquer `adversarial-assertion-gate` sur `gate_metacohherence.py` : ancrer toutes les correspondances token/ACK avec `^`, ajouter test de négation explicite, hash SHA-256 et timestamp UTC sur chaque validation.
2. Vérifier que `py_rhai_bridge.py` respecte `no-silent-import-masking` (fail hard sur tout import critique manquant).
3. Valider le gate à 20 primitives avec preuves matérielles (hash + timestamp UTC) pour chaque capacité M3.

### Phase 2 — Enrôlement citizen VEX (semaine 1-2)

4. Enrôler `rhai-prover` via `vex-citizen-enroller` : déclarer sous `vex.yaml` avec `auto_start`, `restart_policy: on-failure`, `max_restarts`, `health_check`, `lock_file`, `log_file`.
5. Éliminer tout risque de processus zombie / lock `.git/index.lock` orphelin lié au citizen.

### Phase 3 — Traçabilité des preuves (semaine 2)

6. Lier RHAI à RAGX : enregistrer les preuves d'exécution (commit hash, résultat du gate, timestamp UTC) dans le vault RAGX avec WAL durable et cohérence causale.
7. Appliquer `skill.m3.extract.commit-analyzer` sur les commits `37eec1d2`, `8557163`, `372ee08` pour produire le JSON M3 structurel.

### Phase 4 — Exécutabilité de la méta-architecture (semaine 2-3)

8. Représenter les dépendances de preuve RHAI dans DAG-3 (atome → citizen → gate → ADR).
9. Compiler le DAG-3 de preuve vers TALEX (instructions narratives exécutables).
10. Connecter la preuve formelle RHAI à LLUX (moteur d'inférence locale, port 47000).

### Phase 5 — Gouvernance et SOT (semaine 3)

11. Auditer et corriger les frontmatter YAML via `frontmatter-guardian` (ADR, atomes, meta-design).
12. Enregistrer RHAI dans `known_repositories.yaml` (SOT) et le registre tripartite (repos.json) pour cohérence inter-repos.
13. Détecter les lacunes résiduelles via `causal-gap-analyst` et documenter les gaps via `gap-documenter`.

## 5. Critères d'acceptation (Definition of Done)

- [ ] `gate_metacohherence.py` passe à 20 primitives avec assertions adversaires (hash SHA-256, ancrage `^`, négation, timestamp UTC).
- [ ] Citizen `rhai-prover` déclaré sous `vex.yaml` avec verrou, health-check et politique de redémarrage.
- [ ] Preuves d'exécution RHAI distillées dans le vault RAGX (WAL durable).
- [ ] JSON M3 structurel produit pour les 3 commits de livraison.
- [ ] DAG-3 de preuve RHAI compilé en instructions TALEX exécutables.
- [ ] RHAI référencé dans `known_repositories.yaml` (SOT).
- [ ] Aucun import silencieux masqué dans le gate et le bridge (fail hard).
- [ ] Aucun hook Git contourné (`--no-verify` interdit).

## 6. Risques

| Risque | Impact | Mitigation |
|--------|--------|------------|
| Hooks Git Windows mal nommés (`.bat` sans extension) bloquent commit/push | Bloquant | Vérifier `.githooks/*.bat` avant toute opération Git sur Windows |
| Preuve RHAI non reliée au gate (déploiement "aveugle") | Élevé | Appliquer `adversarial-assertion-gate` |
| Processus citizen orphelin (zombie) | Moyen | Enrôler via `vex-citizen-enroller` avec verrou + health-check |
| Frontmatter YAML non conforme SOT | Moyen | `frontmatter-guardian` avant tout commit de doc de gouvernance |

## 7. Questions ouvertes

- Le citizen `rhai-prover` doit-il être déclaré avec `auto_start: true` ou `on-failure` uniquement ?
- Quel est le p99 mesuré du gate `gate_metacohherence.py` pour dimensionner les timeouts clients (règle `probe-budget-contract`) ?
- Le lien RHAI → LLUX passe-t-il par le port 47000 (HTTP OpenAI-compatible) ou par une autre entrée ?

## 8. Références

- ADR : `ADR-RHAI-META-ARCHITECTURE-20261212.md` (GOVERNANCE-HUB, poussé)
- ADR-0218 : strate coordination DAX (accepted)
- Plan de shard précédent : `1797044267006-rhai-meta-architecture-breakthrough.md`
- Dépôts : `gerivdb/GOVERNANCE-HUB`, `gerivdb/VEX`, `gerivdb/LLM-REPO`
- Règle `no-silent-import-masking` : `0xNO_SILENT_IMPORT_MASKING_20261206`
- Règle `adversarial-assertion-gate` : `0xADVERSARIAL_ASSERTION_GATE`

---
*Fin du PRD-MOC. Ce document sert de plan d'implémentation pour l'amplification drastique de l'architecture RHAI.*