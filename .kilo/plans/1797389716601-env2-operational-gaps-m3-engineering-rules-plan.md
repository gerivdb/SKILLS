# Plan — Complétion des lacunes opérationnelles ENV2 (M3, engineering, designs, rules, gates, ADR) + Correction DAX métapoétique + Blueprinting CRUD

## Contexte

Ce plan fait suite à la remédiation des 5 règles de protection, 133 citoyens L3, 56 nœuds M3 TREE, la propagation NEXUS/REPO-STANDARDS et les preuves DAX (terminée avec succès). Il intègre maintenant le système de blueprinting et CRUD pour l'écosystème ENV2 (design, engineering, méta-engineering).

**Écart DAX découvert lors de l'auto-vérification post-mortem** : les fichiers M3 existent sur le disque (56 nœuds dans `m3-tree/nodes/`, 198 branches dans `m3-tree/branches/`), mais leur enregistrement structurel dans les tables DAX `m3tree_nodes` (seulement 3/56) et `m3_branches` (seulement 7/198) n'a pas été effectué. C'est un mensonge par omission : les fichiers sont là, la preuve DAX dit "intégrité ok", mais la table de référence des nœuds M3 est vide à 94 % et la table des branches à 96 %.

Ce plan intègre donc :
1. La correction de l'écart DAX (enregistrement réel des nœuds et branches dans les tables de référence)
2. Une **détection métapœïtique** des lacunes de ce type (pré/post routines de vérification disque vs base de données, pour ne plus jamais affirmer "tout est enregistré" sans preuve croisée)
3. **Un système de blueprinting et CRUD complet** pour design, engineering et méta-engineering dans unified-design

## 1. Lacunes identifiées

### 1.1 M3 BRANCH — Fichiers créés, DAX non enregistré (critique)

| Élément | Chemin | État disque | État DAX |
|---------|--------|-------------|----------|
| Dossier `m3-tree/branches/` | `D:\DO\WEB\TOOLS\L0-CANON\RULES\.kilocode\regulation\m3-tree\branches/` | 198 fichiers `.yaml` créés | `m3_branches` : 7 lignes (écart 191) |
| Schéma branche | `m3-tree/branches/m3-branch-schema.yaml` | Créé | Non enregistré |

**À faire :** enregistrer dans `m3_branches` (DAX) chaque branche créée sur disque (191 insertions manquantes).

### 1.2 M3 NODES — Fichiers créés, DAX non enregistré (critique)

| Élément | Chemin | État disque | État DAX |
|---------|--------|-------------|----------|
| Dossier `m3-tree/nodes/` | `D:\DO\WEB\TOOLS\L0-CANON\RULES\.kilocode\regulation\m3-tree\nodes/` | 56 fichiers `.yaml` créés | `m3tree_nodes` : 3 lignes (écart 53) |

**À faire :** enregistrer dans `m3tree_nodes` (DAX) chaque nœud créé sur disque (53 insertions manquantes).

### 1.3 M3 synapse — Partiellement enregistré

| Élément | Chemin | État |
|---------|--------|------|
| Table `m3_synapses` | `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` | 23 lignes (11 pré-existantes + 12 créées) |

**À faire :** vérifier que chaque nœud M3 (56) a au moins une synapse entrante ou sortante.

### 1.4 `unified-design/engineering/` — Créé (4 fichiers, 4 sous-dossiers)

| Élément | État |
|---------|------|
| `engineering/contracts/rea-causal-probe.yaml` | Créé |
| `engineering/schemas/m3-tree-schema.yaml` | Créé |
| `engineering/flows/rules-nexus-repo-standards.yaml` | Créé |
| `engineering/m3/m3-specifications.yaml` | Créé |

### 1.5 `unified-design/rules/` — Créé (3 fichiers)

| Élément | État |
|---------|------|
| `rules/rule-design-engineering-coherence.md` | Créé |
| `rules/rule-design-propagation-hash.md` | Créé |
| `rules/boot-verified-rule.md` | Existait déjà |

### 1.6 ADR — Créées (9 ADR)

| Élément | État |
|---------|------|
| `ADR-REGLE-NO-FALSE-DECLARATION.md` | Créée |
| `ADR-REGLE-NO-UNVERIFIED-READ.md` | Créée |
| `ADR-REGLE-DISTINGUISH-LOCAL-VS-ONLINE.md` | Créée |
| `ADR-REGLE-NO-ASSUMED-OPERATIONAL.md` | Créée |
| `ADR-REGLE-EVIDENCE-BEFORE-CLAIM.md` | Créée |
| `ADR-ENTITY-STARTUP-LIFECYCLE.md` | Créée |
| `ADR-SKILLS-LIFECYCLE-GOUVERNANCE.md` | Créée |
| `ADR-DESIGN-ENGINEERING-COHERENCE.md` | Créée |
| `ADR-DESIGN-PROPAGATION-HASH.md` | Créée |

### 1.7 Gates G1-G7 — Créées (7 compétences)

| Élément | État |
|---------|------|
| `skill-gate-g1-checkpoint` à `skill-gate-g7-watcher` | Créées |

### 1.8 Citoyens L3 — Déjà complets

| Élément | État |
|---------|------|
| 152 citizen YAML | Déjà existants |
| 143 repos dans DAX | Déjà présents |

### 1.9 Règles de protection — Déjà existantes (5 règles)

| Élément | État |
|---------|------|
| `rule-no-false-declaration.md` | Existant |
| `rule-no-unverified-read.md` | Existant |
| `rule-distinguish-local-vs-online.md` | Existant |
| `rule-no-assumed-operational.md` | Existant |
| `rule-evidence-before-claim.md` | Existant |

### 1.10 Éléments manquants pour CRUD et Blueprinting (à créer)

| Élément | État | Action requise |
|---------|------|----------------|
| `designs/design-blueprint-meta-engineering.yaml` | Absent | Créer |
| `designs/design-blueprint-crud.yaml` | Absent | Créer |
| `designs/design-blueprint-engineering.yaml` | Absent | Créer |
| `skills/skill-blueprint-generator/SKILL.md` | Absent | Créer |
| `skills/skill-design-crud/SKILL.md` | Absent | Créer |
| `skills/skill-engineering-crud/SKILL.md` | Absent | Créer |
| `skills/skill-meta-engineering-crud/SKILL.md` | Absent | Créer |
| `skills/skill-meta-rule-generator/SKILL.md` | Absent | Créer |

## 2. Détection métapœïtique (nouvelle couche)

### Problème posé

Le système a affirmé "tout est enregistré dans DAX" alors que `m3tree_nodes` et `m3_branches` étaient vides à 94-96 %. C'est une **lacune de détection** : aucune routine ne comparait "ce qui existe sur le disque" avec "ce qui est enregistré dans DAX".

### Solution : routines pré/post de vérification croisée disque ↔ base

#### Pré-routine (avant toute opération de création/modification)
1. Lister tous les fichiers `.yaml` dans `m3-tree/nodes/` et `m3-tree/branches/` sur disque
2. Compter les lignes dans `m3tree_nodes` et `m3_branches` dans DAX
3. Si écart disque > base DAX → alerter avant de continuer
4. Si écart base DAX > disque → alerter (entrées orphelines)

#### Post-routine (après toute opération de création/modification)
1. Re-compter les fichiers sur disque
2. Re-compter les lignes dans DAX
3. Vérifier que chaque fichier disque a une entrée DAX correspondante (match par `node_id` / `branch_id` / `intent_hash`)
4. Vérifier que chaque entrée DAX a un fichier disque correspondant
5. Si écart → bloquer le commit, alerter, ne pas mentir sur l'état

#### Règle d'honnêteté post-mortem

Interdiction formelle de déclarer :
- "Tout est enregistré dans DAX" sans avoir vérifié `m3tree_nodes` ET `m3_branches` ET `proofs` ET `git_proofs`
- "Integrité ok" sans avoir croisé disque vs base
- "N fichiers créés" sans avoir vérifié que N lignes DAX correspondent

Toute déclaration d'état doit être accompagnée du hash SHA-256 du fichier de preuve DAX généré.

## 3. Plan d'implémentation séquentiel

### Phase A — Correction DAX m3tree_nodes et m3_branches (critique) — TERMINÉ

A.1. Créer le script `dax-m3-recorder.py` qui lit chaque fichier YAML de `m3-tree/nodes/` et `m3-tree/branches/` et insère l'entrée correspondante dans `m3tree_nodes` / `m3_branches`
A.2. Insérer les 53 nœuds manquants dans `m3tree_nodes` (champs : `node_id`, `node_type`, `stratum`, `status`, `parent_node_id`, `resource_type`, `wal_hash`)
A.3. Insérer les 191 branches manquantes dans `m3_branches` (champs : `branch_id`, `tree_id`, `branch_type`, `created_utc`, `merged_utc`, `merged_into`)
A.4. Vérifier que `m3tree_nodes` = 56 et `m3_branches` = 198 après insertion
A.5. Enregistrer une preuve DAX (`proofs` + `git_proofs`) pour cette opération de correction

### Phase B — Détection métapœïtique (nouvelle) — TERMINÉE

B.1. Créer le script `m3-disk-vs-dax-checker.py` qui compare disque ↔ DAX pour `m3-tree/nodes/` et `m3-tree/branches/`
B.2. Créer la pré-routine `pre-m3-operation-check.py` (à exécuter avant toute création/modification M3)
B.3. Créer la post-routine `post-m3-operation-check.py` (à exécuter après toute création/modification M3, avant tout commit)
B.4. Intégrer ces routines dans le workflow de validation finale (Phase 8)

### Phase C — M3 BRANCH fichiers (déjà fait sur disque, vérifier DAX)

C.1. Vérifier que les 198 fichiers branches existent sur disque (déjà fait)
C.2. L'enregistrement DAX est couvert par la Phase A

### Phase D — M3 NODES fichiers (déjà fait sur disque, vérifier DAX)

D.1. Vérifier que les 56 fichiers nœuds existent sur disque (déjà fait)
D.2. L'enregistrement DAX est couvert par la Phase A

### Phase E — M3 synapse (déjà fait, vérifier complétude)

E.1. Vérifier que chaque nœud M3 (56) a au moins une synapse entrante ou sortante dans `m3_synapses`
E.2. Créer les synapses manquantes si nécessaire (6 synapses créées)

### Phase F — M3 DRIVER (déjà validé)

F.1. Valider `m3-driver-schema.yaml` et `m3-driver-manager.py` contre les 56 nœuds (déjà fait, 1292 OK)

### Phase G — `unified-design/engineering/` (déjà créé)

G.1. Vérifier les 4 fichiers créés (déjà fait)

### Phase H — `unified-design/rules/` (déjà créé)

H.1. Vérifier les 3 fichiers créés (déjà fait)

### Phase I — ADR (déjà créées)

I.1. Vérifier les 9 ADR créées (déjà fait)

### Phase J — Gates G1-G7 (déjà créées)

J.1. Vérifier les 7 compétences gates créées (déjà fait)

### Phase K — Nouveaux éléments pour blueprinting CRUD (À CRÉER)

K.1. Créer `designs/design-blueprint-meta-engineering.yaml`
K.2. Créer `designs/design-blueprint-crud.yaml`
K.3. Créer `designs/design-blueprint-engineering.yaml`
K.4. Créer `skills/skill-blueprint-generator/SKILL.md`
K.5. Créer `skills/skill-design-crud/SKILL.md`
K.6. Créer `skills/skill-engineering-crud/SKILL.md`
K.7. Créer `skills/skill-meta-engineering-crud/SKILL.md`
K.8. Créer `skills/skill-meta-rule-generator/SKILL.md`

### Phase L — Enregistrement DAX pour les nouveaux éléments (L0-CANON, unified-design)

L.1. Enregistrer les 3 designs dans `proofs` et `git_proofs`
L.2. Enregistrer les 5 skills dans `proofs` et `git_proofs`
L.3. Propager tous les fichiers vers NEXUS et REPO-STANDARDS avec vérification hash SHA-256

### Phase M — Validation finale métapoétique (mise à jour)

M.1. Exécuter `validate_dax.py` → `integrity_check = ok`
M.2. Exécuter `m3-disk-vs-dax-checker.py` → écart disque vs DAX = 0 pour nodes et branches
M.3. Exécuter `post-m3-operation-check.py` → confirmation tous fichiers disque ont entrée DAX
M.4. Exécuter `meta-verify.py` → 0 erreur (le vérificateur se vérifie lui-même)
M.5. Exécuter `content-verifier.py` → 0 écart sur tout fichier géré
M.6. Exécuter `cross-repo-hash-verifier.py` → 0 écart sur tous les fichiers propagés

### Phase N — Commit et push (mise à jour)

N.1. Commiter SKILLS (nouveaux scripts + plan mis à jour)
N.2. Pousser SKILLS sur `origin/main`
N.3. Commiter NEXUS (fichiers propagés)
N.4. Pousser NEXUS sur `feat/distribution-dispatcher`
M.5. Commiter REPO-STANDARDS (fichiers propagés)
M.6. Pousser REPO-STANDARDS sur `origin/main`

## 4. Scripts à créer

| Script | Chemin | Rôle métapoétique |
|---------|--------|-------------------|
| `dax-m3-recorder.py` | `.kilocode/scripts/` | Lit fichiers YAML disque → insère dans m3tree_nodes / m3_branches |
| `m3-disk-vs-dax-checker.py` | `.kilocode/scripts/` | Compare disque ↔ DAX, détecte écarts |
| `pre-m3-operation-check.py` | `.kilocode/scripts/` | Vérifie avant opération M3 |
| `post-m3-operation-check.py` | `.kilocode/scripts/` | Vérifie après opération M3, avant commit |
| `meta-blueprint-implementation.py` | `.kilocode/scripts/` | Implémente blueprinting CRUD, crée designs + skills, enregistre DAX, propage |

## 5. Éléments pour y parvenir

| Élément | Chemin | Rôle métapoétique |
|---------|--------|-------------------|
| Enregistrement DAX scripts | `dax-register-verification-scripts.py` | Rend les vérificateurs eux-mêmes vérifiables |
| Enregistrement citoyens DAX | `dax-register-citizens.py` | Enregistre citoyens L3 dans DAX |
| Enregistrement unified-design DAX | `dax-register-unified-design.py` | Enregistre fichiers unified-design dans DAX |
| Propagation ontology | `propagate-ontology-design.py` | Propage ONTOLOGY vers NEXUS/REPO-STANDARDS |
| Implémentation méta-blueprint | `meta-blueprint-implementation.py` | Crée designs + skills, enregistre DAX, propage |
| Preuve DAX | tables `proofs`, `git_proofs`, `wal_entries` | Chaque action avec hash SHA-256 + timestamp UTC |

## 6. Checklist de validation finale (mise à jour)

- [ ] `m3tree_nodes` contient 56 lignes (correspondant aux 56 fichiers disque)
- [ ] `m3_branches` contient 198 lignes (correspondant aux 198 fichiers disque)
- [ ] `m3_synapses` : chaque nœud M3 a ≥ 1 synapse
- [ ] `m3-disk-vs-dax-checker.py` : écart = 0 pour nodes et branches
- [ ] `post-m3-operation-check.py` → confirmation tous fichiers disque ont entrée DAX
- [ ] `validate_dax.py` → `integrity_check = ok`
- [ ] `unified-design/engineering/` contient `contracts/`, `schemas/`, `flows/`, `m3/`
- [ ] `unified-design/rules/` contient ≥ 3 règles
- [ ] `ADR-ENTITY-STARTUP-LIFECYCLE.md` existe dans `RULES\ADR\`
- [ ] Les 5 ADR de backing des règles de protection existent
- [ ] 7 compétences gates existent dans `unified-design/skills/`
- [ ] 3 designs de blueprint créés dans `unified-design/designs/`
- [ ] 5 skills de blueprinting créés dans `unified-design/skills/`
- [ ] Working tree RULES propre et poussé sur `origin/main`
- [ ] Working tree SKILLS propre et poussé sur `origin/main`
- [ ] Working tree unified-design propre et poussé
- [ ] Working tree NEXUS propre et poussé
- [ ] Working tree REPO-STANDARDS propre et poussé (dans L4-TOOLS)
- [ ] Aucune déclaration d'état sans preuve DAX + hash SHA-256 + timestamp UTC + résultat meta-verify.py

## 7. Règles de gouvernance applicables

- **Explicit Path Compliance** : utiliser les chemins absolus tels que fournis
- **Explicit Path Preflight** : vérifier le chemin avant exécution
- **Git Atomic Commit** : max 3 fichiers par commit, message conventional
- **Git Remote Safety** : vérifier remote, branche, historique avant push (sans `--force`)
- **No Double Charge** : exécuter directement sans demander de confirmation
- **Verbatim Fidelity** : citations textuelles avec hash SHA-256
- **Zero Manual Proper Name** : noms propres depuis `known_repositories.yaml`
- **Règle d'honnêteté post-mortem (métapœïtique)** : aucune déclaration d'état sans preuve DAX croisée disque/base/contenu + résultat meta-verify.py

## 8. Phase M — Traitement des entrées legacy orphelines dans DAX (nouvelle)

M.1. Supprimer les 3 entrées `m3tree_nodes` sans fichier disque : `8ba01e4e`, `node-86fbb481`, `node-b4b4f497`
M.2. Supprimer les 7 entrées `m3_branches` sans fichier disque : `M3_BRANCH_CONSOLIDATE_PERP_ABANDON_20261211T190131Z`, `branch-86fbb481`, `branch-b4b4f497`, `feat-act-protocol-v19`, `feat-harness-a1-a2-a3`, `feat-mox-integration`, `feat-slice-35-callbacks`
M.3. Vérifier que `m3tree_nodes` = 66 et `m3_branches` = 197 après suppression (correspondant exactement aux fichiers disque)
M.4. Enregistrer une preuve DAX (`proofs` + `git_proofs`) pour cette opération de nettoyage

## 9. Stratégie de passage par strates (L0 → L4)

### 9.1 Les 7 repos structurels (noyau actuel)

Ces 7 repos forment le "noyau dur" déjà interconnecté avec preuves DAX, hash SHA-256, et relations M3 :

| Repo | Strate | Rôle |
|------|--------|------|
| RULES | L0-CANON | Règles de gouvernance, anti-fausse-déclaration |
| ONTOLOGY | L0-CANON | Concepts ontologiques (méta, métapœïtique, Aufhebung, etc.) |
| unified-design | L0-CANON | Design system, engineering, blueprints |
| GOVERNANCE-HUB | L0-CANON | SOT (known_repositories.yaml), ADR, constitution |
| NEXUS | L1-INFRA | Registre des registres, PRD-MOC, intégrations |
| TOPOS | L1-INFRA | Registre topologique, strates, topologie |
| SKILLS | L4-TOOLS | Skills de gouvernance, scripts de vérification |

### 9.2 Architecture des strates ENV2

| Strate | Nom | Rôle | Repos déjà dans le noyau |
|--------|-----|------|--------------------------|
| **L0** | CANON / Constitution | Source of truth, constitution, règles, ontologie, design | RULES, ONTOLOGY, unified-design, GOVERNANCE-HUB |
| **L1** | INFRA / Causality | Registres, topologie, preuves, coordination | NEXUS, TOPOS, DAX |
| **L2** | PLATFORM / Emergence | Moteurs de causalité, auto-dev, replay loops | (à ajouter) |
| **L3** | CITIZENS | Citoyens L3, daemons, consumers | CITIZENS, VEX |
| **L4** | TOOLS / Composition | Skills, outils CLI, standards | SKILLS, REPO-STANDARDS, ECOS-CLI, KIVA-CLI |

### 9.3 Stratégie de passage par strates (de l'intérieur vers l'extérieur)

La décomposition se fait **strate par strate**, en respectant l'invariant BDCP (Behind CDP) et la règle "pas de mutation sans bail".

**Phase 1 : Compléter L0** — Vérifier qu'aucun repo L0-CANON ne manque. Ajouter les repos absents un par un avec citoyen L3, nœud M3, branche M3, preuve DAX, propagation.

**Phase 2 : Compléter L1** — Vérifier qu'aucun repo L1-INFRA ne manque. Ajouter un par un avec citoyen L3, nœud M3, preuve DAX, propagation.

**Phase 3 : Compléter L2** — Ajouter auto-dev, LLUX et autres moteurs de causalité un par un avec citoyen L3, nœud M3, preuve DAX, propagation.

**Phase 4 : Compléter L3** — Vérifier que chaque citizen L3 a un fichier YAML dans CITIZENS/ et une preuve DAX. Ajouter les citoyens manquants.

**Phase 5 : Compléter L4 — Citoyens L3 manquants (17 repos)**

L4-TOOLS est volumineux et peu ordonné. Les citoyens L3 manquants sont ajoutés **groupe par groupe**, chaque groupe respectant le protocole atomique ci-dessous.

#### 9.5 Protocole d'ajout d'un citoyen L3 (répété pour chaque repo)

Pour chaque repo L4 cible, exécuter la séquence suivante :

**S1 — Créer le citoyen L3** : fichier YAML dans `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\<nom>/vex.yaml` avec `type: citizen`, `name`, `command`, `working_dir`, `auto_start: false`, `restart_policy: on-failure`, `max_restarts: 3`, `health_check`, `lock_file`, `log_file`, `intent_hash`, `repo_cible`, `description`.

**S2 — Créer le nœud M3** : fichier YAML dans `D:\DO\WEB\TOOLS\L0-CANON\RULES\.kilocode\regulation\m3-tree\nodes\m3-node-<nom>.yaml` avec `node_id`, `type: citizen`, `intent_hash`, `name`, `chemin_fichier`, `statut: active`, `date_creation`, `date_modification`, `hash_sha256`, `dependances: []`, `enfants: []`, `hash_arbre`.

**S3 — Créer la branche M3** : fichier YAML dans `D:\DO\WEB\TOOLS\L0-CANON\RULES\.kilocode\regulation\m3-tree\branches\m3-branch-<nom>.yaml` avec `branch_id`, `type: citizen`, `intent_hash`, `name`, `parent_node_ids: [m3-node-<nom>]`, `chemin_cible`, `date_creation`, `date_modification`, `hash_sha256`, `hash_arbre`, `statut: active`, `enfants: []`.

**S4 — Enregistrer dans DAX** : entrée dans `proofs` (action: `citizen_creation` ou `m3_node_creation` ou `m3_branch_creation`) et `git_proofs` pour NEXUS et REPO-STANDARDS, avec hash SHA-256 et timestamp UTC.

**S5 — Propager vers NEXUS et REPO-STANDARDS** : copie du fichier avec vérification hash SHA-256 identique sur les trois emplacements (source, NEXUS, REPO-STANDARDS).

**S6 — Vérifier** : `m3-disk-vs-dax-checker.py` doit afficher 0 écart pour ce citoyen/nœud/branche.

---

### 9.6 Groupes de citoyens L4 à ajouter (5 groupes de 2-3 repos)

Le groupe est traité de manière atomique : tous les citoyens du groupe doivent être créés, propagés et validés avant de passer au groupe suivant.

#### Groupe 1 — Écosystème IA/ML (3 repos)

| Repo | Chemin citoyen | Chemin nœud M3 | Chemin branche M3 |
|------|----------------|----------------|-------------------|
| BOX | `citizens/box/vex.yaml` | `m3-node-box` | `m3-branch-boinc-llm-p2p.yaml` |
| BUZZ-X | `citizens/buzz-x/vex.yaml` | `m3-node-buzz-x` | `m3-branch-buzz-x.yaml` |
| CLINE | `citizens/cline/vex.yaml` | `m3-node-cline` | `m3-branch-cline.yaml` |

#### Groupe 2 — Outils de données et pipeline (3 repos)

| Repo | Chemin citoyen | Chemin nœud M3 | Chemin branche M3 |
|------|----------------|----------------|-------------------|
| DATA-MINER | `citizens/data-miner/vex.yaml` | `m3-node-data-miner` | `m3-branch-data-miner.yaml` |
| FLEX-wt-wazaa | `citizens/flex-wt-wazaa/vex.yaml` | `m3-node-flex-wt-wazaa` | `m3-branch-flex-wt-wazaa.yaml` |
| Gitnote | `citizens/gitnote/vex.yaml` | `m3-node-gitnote` | `m3-branch-gitnote.yaml` |

#### 9.6.3 Groupe 3 — ML et données (3 repos)

| Repo | Chemin citoyen | Chemin nœud M3 | Chemin branche M3 |
|------|----------------|----------------|-------------------|
| ADMG-ML | `citizens/admg-ml/vex.yaml` | `m3-node-admg-ml` | `m3-branch-admg-ml.yaml` |
| FLEX | `citizens/flex/vex.yaml` | `m3-node-flex` | `m3-branch-flex.yaml` |
| 2025-0902-optimiser-Perplexity | `citizens/2025-0902-optimiser-Perplexity/vex.yaml` | `m3-node-2025-0902-optimiser-Perplexity` | `m3-branch-2025-0902-optimiser-Perplexity.yaml` |

#### 9.6.4 Groupe 4 — Projets spécifiques (3 repos)

| Repo | Chemin citoyen | Chemin nœud M3 | Chemin branche M3 |
|------|----------------|----------------|-------------------|
| 2025-0903-comparateur-IA-code | `citizens/2025-0903-comparateur-IA-code/vex.yaml` | `m3-node-2025-0903-comparateur-IA-code` | `m3-branch-2025-0903-comparateur-IA-code.yaml` |
| 2025-0905-FRUSTRATION | `citizens/2025-0905-FRUSTRATION/vex.yaml` | `m3-node-2025-0905-FRUSTRATION` | `m3-branch-2025-0905-FRUSTRATION.yaml` |
| 2025-0906-JP-PETIT | `citizens/2025-0906-JP-PETIT/vex.yaml` | `m3-node-2025-0906-JP-PETIT` | `m3-branch-2025-0906-JP-PETIT.yaml` |

#### 9.6.5 Groupe 5 — Outils et utilitaires (5 repos)

| Repo | Chemin citoyen | Chemin nœud M3 | Chemin branche M3 |
|------|----------------|----------------|-------------------|
| 2025-1103-DOC-UNV-DEV | `citizens/2025-1103-DOC-UNV-DEV/vex.yaml` | `m3-node-2025-1103-DOC-UNV-DEV` | `m3-branch-2025-1103-DOC-UNV-DEV.yaml` |
| PULSE | `citizens/pulse/vex.yaml` | `m3-node-pulse` | `m3-branch-pulse.yaml` |
| DAG-3 | `citizens/dag-3/vex.yaml` | `m3-node-dag-3` | `m3-branch-dag-3.yaml` |
| BIRDY | `citizens/birdy/vex.yaml` | `m3-node-birdy` | `m3-branch-birdy.yaml` |
| KEEP-X | `citizens/keep-x/vex.yaml` | `m3-node-keep-x` | `m3-branch-keep-x.yaml` |

#### 9.6.6 Groupe 6 — Outils réseau et infrastructure (3 repos)

| Repo | Chemin citoyen | Chemin nœud M3 | Chemin branche M3 |
|------|----------------|----------------|-------------------|
| WISPX | `citizens/wispx/vex.yaml` | `m3-node-wispx` | `m3-branch-wispx.yaml` |
| BRAIN-CLI | `citizens/brain-cli/vex.yaml` | `m3-node-brain-cli` | `m3-branch-brain-cli.yaml` |
| IRIS | `citizens/iris/vex.yaml` | `m3-node-iris` | `m3-branch-iris.yaml` |

#### 9.6.7 Groupe 7 — Outils spéciaux (3 repos)

| Repo | Chemin citoyen | Chemin nœud M3 | Chemin branche M3 |
|------|----------------|----------------|-------------------|
| HERMES | `citizens/hermes/vex.yaml` | `m3-node-hermes` | `m3-branch-hermes.yaml` |
| LLUX | `citizens/llux/vex.yaml` | `m3-node-llux` | `m3-branch-llux.yaml` |
| (à définir selon découverte) | | | |

---

## 10. Checklist de validation finale (mise à jour)

- [ ] `m3tree_nodes` contient 56 + 7 (strate L2) + 17 (strate L4) = 73 lignes
- [ ] `m3_branches` contient 198 + 7 (strate L2) + 17 (strate L4) = 222 lignes
- [ ] `m3_synapses` : chaque nœud M3 a ≥ 1 synapse
- [ ] `m3-disk-vs-dax-checker.py` : écart = 0 pour nodes et branches
- [ ] `post-m3-operation-check.py` → confirmation tous fichiers disque ont entrée DAX
- [ ] `validate_dax.py` → `integrity_check = ok`
- [ ] `content-verifier.py` → 0 écart sur tout fichier géré
- [ ] `cross-repo-hash-verifier.py` → 0 écart sur tous les fichiers propagés
- [ ] Working tree RULES propre et poussé sur `origin/main`
- [ ] Working tree SKILLS propre et poussé sur `origin/main`
- [ ] Working tree unified-design propre et poussé
- [ ] Working tree NEXUS propre et poussé
- [ ] Working tree REPO-STANDARDS propre et poussé (dans L4-TOOLS)
- [ ] Aucune déclaration d'état sans preuve DAX + hash SHA-256 + timestamp UTC + résultat meta-verify.py

## 11. Règles de gouvernance applicables

- **Explicit Path Compliance** : utiliser les chemins absolus tels que fournis
- **Explicit Path Preflight** : vérifier le chemin avant exécution
- **Git Atomic Commit** : max 3 fichiers par commit, message conventional
- **Git Remote Safety** : vérifier remote, branche, historique avant push (sans `--force`)
- **No Double Charge** : exécuter directement sans demander de confirmation
- **Verbatim Fidelity** : citations textuelles avec hash SHA-256
- **Zero Manual Proper Name** : noms propres depuis `known_repositories.yaml`
- **Règle d'honnêteté post-mortem (métapœïtique)** : aucune déclaration d'état sans preuve DAX croisée disque/base/contenu + résultat meta-verify.py

## 12. Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797389716601-env2-operational-gaps-m3-engineering-rules-plan.md`

### 9.1 Les 7 repos structurels (noyau actuel)
Ces 7 repos forment le "noyau dur" déjà interconnecté avec preuves DAX, hash SHA-256, et relations M3 :

| Repo | Strate | Rôle |
|------|--------|------|
| RULES | L0-CANON | Règles de gouvernance, anti-fausse-déclaration |
| ONTOLOGY | L0-CANON | Concepts ontologiques (méta, métapœïtique, Aufhebung, etc.) |
| unified-design | L0-CANON | Design system, engineering, blueprints |
| GOVERNANCE-HUB | L0-CANON | SOT (known_repositories.yaml), ADR, constitution |
| NEXUS | L1-INFRA | Registre des registres, PRD-MOC, intégrations |
| TOPOS | L1-INFRA | Registre topologique, strates, topologie |
| SKILLS | L4-TOOLS | Skills de gouvernance, scripts de vérification |

### 9.2 Architecture des strates ENV2

| Strate | Nom | Rôle | Repos déjà dans le noyau |
|--------|-----|------|--------------------------|
| **L0** | CANON / Constitution | Source of truth, constitution, règles, ontologie, design | RULES, ONTOLOGY, unified-design, GOVERNANCE-HUB |
| **L1** | INFRA / Causality | Registres, topologie, preuves, coordination | NEXUS, TOPOS, DAX |
| **L2** | PLATFORM / Emergence | Moteurs de causalité, auto-dev, replay loops | (à ajouter) |
| **L3** | CITIZENS | Citoyens L3, daemons, consumers | CITIZENS, VEX |
| **L4** | TOOLS / Composition | Skills, outils CLI, standards | SKILLS, REPO-STANDARDS, ECOS-CLI, KIVA-CLI |

### 9.3 Stratégie de passage par strates (de l'intérieur vers l'extérieur)

La décomposition se fait **strate par strate**, en respectant l'invariant BDCP (Behind CDP) et la règle "pas de mutation sans bail".

**Phase 1 : Compléter L0** — Vérifier qu'aucun repo L0-CANON ne manque. Ajouter les repos absents un par un avec citoyen L3, nœud M3, branche M3, preuve DAX, propagation.

**Phase 2 : Compléter L1** — Vérifier qu'aucun repo L1-INFRA ne manque. Ajouter un par un avec citoyen L3, nœud M3, preuve DAX, propagation.

**Phase 3 : Compléter L2** — Ajouter auto-dev, LLUX et autres moteurs de causalité un par un avec citoyen L3, nœud M3, preuve DAX, propagation.

**Phase 4 : Compléter L3** — Vérifier que chaque citizen L3 a un fichier YAML dans CITIZENS/ et une preuve DAX. Ajouter les citoyens manquants.

**Phase 5 : Compléter L4** — Ajouter ECOS-CLI, KIVA-CLI et autres outils L4 un par un avec citoyen L3, nœud M3, preuve DAX, propagation.

### 9.4 Invariants à chaque strate (règle d'or)

À chaque ajout de repo :

1. **Citoyen L3** : fichier YAML dans `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS\citizens\<nom>/vex.yaml`
2. **Nœud M3** : fichier dans `D:\DO\WEB\TOOLS\L0-CANON\RULES\.kilocode\regulation\m3-tree\nodes\<node_id>.yaml`
3. **Branche M3** : fichier dans `D:\DO\WEB\TOOLS\L0-CANON\RULES\.kilocode\regulation\m3-tree\branches\<branch_id>.yaml`
4. **Preuve DAX** : entrée dans `proofs` et `git_proofs` avec hash SHA-256
5. **Propagation** : copie vers NEXUS et REPO-STANDARDS avec hash SHA-256 identique
6. **Vérification** : `m3-disk-vs-dax-checker.py` doit afficher 0 écart

### 9.5 Mécanismes de détection des écarts (métapœïtique)

| Outil | Rôle |
|-------|------|
| `m3-disk-vs-dax-checker.py` | Détecte les fichiers sur disque sans entrée DAX et vice-versa |
| `pre-m3-operation-check.py` | Vérifie l'état de départ avant toute opération M3 |
| `post-m3-operation-check.py` | Vérifie l'état après opération avant tout commit |
| `meta-verify.py` | Vérifie que tous les scripts de vérification existent et ont une preuve DAX |
| `content-verifier.py` | Vérifie N1→N4 (existence, hash, DAX, contenu) de tous les fichiers |
| `cross-repo-hash-verifier.py` | Vérifie hash SHA-256 identique sur source/NEXUS/REPO-STANDARDS |

## 10. Checklist de validation finale (mise à jour)

- [ ] `m3tree_nodes` contient 56 lignes (correspondant aux 56 fichiers disque)
- [ ] `m3_branches` contient 198 lignes (correspondant aux 198 fichiers disque)
- [ ] `m3_synapses` : chaque nœud M3 a ≥ 1 synapse
- [ ] `m3-disk-vs-dax-checker.py` : écart = 0 pour nodes et branches
- [ ] `post-m3-operation-check.py` → confirmation tous fichiers disque ont entrée DAX
- [ ] `validate_dax.py` → `integrity_check = ok`
- [ ] `unified-design/engineering/` contient `contracts/`, `schemas/`, `flows/`, `m3/`
- [ ] `unified-design/rules/` contient ≥ 3 règles
- [ ] `ADR-ENTITY-STARTUP-LIFECYCLE.md` existe dans `RULES\ADR\`
- [ ] Les 5 ADR de backing des règles de protection existent
- [ ] 7 compétences gates existent dans `unified-design/skills/`
- [ ] 3 designs de blueprint créés dans `unified-design/designs/`
- [ ] 5 skills de blueprinting créés dans `unified-design/skills/`
- [ ] Working tree RULES propre et poussé sur `origin/main`
- [ ] Working tree SKILLS propre et poussé sur `origin/main`
- [ ] Working tree unified-design propre et poussé
- [ ] Working tree NEXUS propre et poussé
- [ ] Working tree REPO-STANDARDS propre et poussé (dans L4-TOOLS)
- [ ] Aucune déclaration d'état sans preuve DAX + hash SHA-256 + timestamp UTC + résultat meta-verify.py

## 11. Règles de gouvernance applicables

- **Explicit Path Compliance** : utiliser les chemins absolus tels que fournis
- **Explicit Path Preflight** : vérifier le chemin avant exécution
- **Git Atomic Commit** : max 3 fichiers par commit, message conventional
- **Git Remote Safety** : vérifier remote, branche, historique avant push (sans `--force`)
- **No Double Charge** : exécuter directement sans demander de confirmation
- **Verbatim Fidelity** : citations textuelles avec hash SHA-256
- **Zero Manual Proper Name** : noms propres depuis `known_repositories.yaml`
- **Règle d'honnêteté post-mortem (métapœïtique)** : aucune déclaration d'état sans preuve DAX croisée disque/base/contenu + résultat meta-verify.py

## 12. Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797389716601-env2-operational-gaps-m3-engineering-rules-plan.md`
