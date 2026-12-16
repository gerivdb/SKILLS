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

## 8. Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797389716601-env2-operational-gaps-m3-engineering-rules-plan.md`
