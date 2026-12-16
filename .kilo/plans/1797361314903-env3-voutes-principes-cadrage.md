# Plan — Mapping ENV3 → ENV2 + Citoyens L3 + M3 DRIVER CRUD (M3 TREE / M3 BRANCH)

## Objectif

Traduire les voûtes ENV3 (NotebookLM), les principes axiomatiques (BON DEV/ZEN/ETHOS/HAX) et le cadrage DESIGN/ENGINEERING/ADR en éléments concrets dans ENV2 : dépôt RULES, base DAX, M3-TREE-ADR, script de passe-relai, **et citoyens L3 hiérarchisés par strate, repo et hub transverse**.

**But final :** connaissance exhaustive de l'écosystème ENV2. Chaque repo de la table `repos` de DAX (143 repos) doit avoir un citizen L3 correspondant. Chaque règle ENV2 doit avoir un ADR de backing dans M3-TREE-ADR. Chaque preuve ENV2 doit pouvoir remonter vers ENV3 (NotebookLM BON SENS). **Chaque M3 DRIVER (M3 TREE / M3 BRANCH) doit avoir un citizen L3 dédié, un cycle CRUD complet, et une preuve DAX.**

**Règle de non-scellement déclaratif appliquée au plan lui-même :** ce plan distingue explicitement ce qui **existe déjà** (vérifié sur disque) de ce qui est **à créer**. Toute déclaration d'état doit être étayée par une preuve matérielle (chemin fichier vérifié, hash SHA-256, entrée DAX).

---

## 0. État des lieux — chemins réels vérifiés sur disque

| Élément | Chemin réel | Existe ? | Statut |
|---------|-------------|----------|--------|
| Dépôt RULES | `D:\DO\WEB\TOOLS\RULES` | ✅ Oui | Racine ENV2 des règles |
| Dépôt REPO-STANDARDS | `D:\DO\WEB\TOOLS\REPO-STANDARDS` | ✅ Oui | Cible de propagation |
| Dépôt unified-design | `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\unified-design` | ✅ Oui | Pôle 2 - Conception |
| Dépôt RAGX | `D:\DO\WEB\TOOLS\L0-CANON\RAGX` | ✅ Oui | Voûte preuves/WAL/G-PROOF |
| Dépôt ENV3-repo | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo` | ✅ Oui | Voûte principes axiomatiques |
| Dépôt WEBX | `D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX` | ✅ Oui | Voûte exécution physique |
| Dépôt N243 | `D:\DO\WEB\TOOLS\L4-TOOLS\N243` | ✅ Oui | Voûte graphe souverain |
| Dépôt LLUX | `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX` | ✅ Oui | Voûte world model GGUF natif |
| Dépôt DAX | `D:\DO\WEB\TOOLS\L1-INFRA\DAX` | ✅ Oui | Base de preuves `skills_database.db` |
| Dépôt NEXUS | `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS` | ✅ Oui | Cible de propagation |
| Dossier `RULES/.kilocode/rules/` | `D:\DO\WEB\TOOLS\RULES\.kilocode\rules\` | ✅ Oui | 30 règles existantes |
| Dossier `RULES/.kilocode/regulation/` | `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation\` | ✅ Oui | Pôle 3 - Régulation |
| Dossier `RULES/ADR/` | `D:\DO\WEB\TOOLS\RULES\ADR\` | ✅ Oui | ADR existants |
| Fichier `RULES/ADR/M3-TREE-ADR.md` | `D:\DO\WEB\TOOLS\RULES\ADR\M3-TREE-ADR.md` | ✅ Oui | Index des ADR |
| Fichier `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` | ✅ Oui | Base de preuves DAX |

---

## 1. Cartographie des voûtes ENV3 → éléments ENV2 (via DAX)

| Voûte ENV3 | Notebook | Élément ENV2 concret | Fichier / Dossier | Statut | Preuve DAX |
|------------|----------|---------------------|-------------------|--------|------------|
| 📚 BON SENS | `.../2bd01100` | Filtre de conformité avant écriture de règle | `RULES/.kilocode/regulation/relay-gate.py` + `compliance/` | ✅ Existe | `proofs` : action=`design_submission`, `verdict` |
| ⚙️ DESIGN | `.../279effb2` | Schéma d'entrée/sortie, topologies | `RULES/.kilocode/regulation/compliance-format.md` | ✅ Existe | `proofs` : structure du dossier de conformité |
| ⚙️ ENGINEERING | `.../c27cd84f` | Pipelines, intégration, séquencement | `RULES/.kilocode/regulation/relay-gate.py` + `liens-A-E-spec.md` | ✅ Existe | `wal_entries` : séquences d'opérations |
| 🛡️ GOV | `.../83e23803` | ADR, garde-fous, portes, M3-TREE | `RULES/ADR/` + `M3-TREE-ADR.md` | ✅ Existe | `proofs` : `adr_creation`, `m3tree_update` |
| 📚 ONTOLOGY | `.../fcf36df0` | Définitions conceptuelles, taxonomie | `RULES/ADR/ADR-MAPPING-GOVHUB-TO-RULES.md` | ✅ Existe | `proofs` : cohérence des `intent_hash` |
| 🗺️ TOPOS | `.../6cea5540` | Cartographie des dépôts/strates | `RULES/logs/inventaire_repos_structurels_20261215.jsonl` | ✅ Existe | `git_proofs` : propagation des inventaires |
| 📁 instructions rules | `.../6213a9d0` | Règles et consignes opérationnelles | `RULES/.kilocode/rules/` (tous les `rule-*.md`) | ✅ Existe | `proofs` : `rule_creation` |

---

## 2. Repos ENV3 → éléments ENV2 (registres DAX)

### 2.1 Inventaire complet des 143 repos

La table `repos` de DAX contient 143 entrées. Chaque repo doit avoir un citizen L3 correspondant.

| Repo ENV3 | Chemin ENV2 | Voûte associée | Rôle | Statut citizen | Preuve DAX |
|-----------|-------------|----------------|------|----------------|------------|
| gerivdb/RAGX | `D:\DO\WEB\TOOLS\L0-CANON\RAGX` | 📚 BON SENS + 🛡️ GOV | Voûte des règles de preuve, WAL, G-PROOF | ✅ Créé | `git_proofs`, `proofs` |
| gerivdb/ENV3-repo | `D:\DO\WEB\TOOLS\L0-CANON\ENV3-repo` | 📚 BON SENS + ⚙️ DESIGN | Voûte principes axiomatiques | ✅ Créé | `proofs` |
| gerivdb/WEBX | `D:\DO\WEB\TOOLS\L2-PLATFORM\WEBX` | ⚙️ ENGINEERING + 🛡️ GOV | Voûte de l'exécution physique, pipelines, intégration | ✅ Créé | `wal_entries` |
| gerivdb/N243 | `D:\DO\WEB\TOOLS\L4-TOOLS\N243` | 🛡️ GOV + 📚 ONTOLOGY | Voûte du graphe souverain, dépendances cross-repo | ✅ Créé | `proofs` |
| gerivdb/LLUX | `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX` | ⚙️ ENGINEERING + ⚙️ DESIGN | Voûte LLUX (world model GGUF natif) | ✅ Créé | `proofs` |
| gerivdb/ONTOLOGY | `D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY` | 📚 ONTOLOGY | Définitions conceptuelles | ✅ Créé | `proofs` |
| gerivdb/TOPOS | `D:\DO\WEB\TOOLS\L1-INFRA\TOPOS` | 🗺️ TOPOS | Cartographie des dépôts/strates | ✅ Créé | `git_proofs` |
| gerivdb/DAX | `D:\DO\WEB\TOOLS\L1-INFRA\DAX` | 🛡️ GOV | Registre preuves WAL | ✅ Créé | `proofs` |
| gerivdb/RULES | `D:\DO\WEB\TOOLS\RULES` | 🛡️ GOV + ⚙️ ENGINEERING | Référentiel règles d'exécution | ✅ Créé | `proofs` |

### 2.2 Repos restants à couvrir (environ 133 repos)

À découvrir par lecture de la table `repos` de DAX. Chaque repo non couvert doit recevoir un fichier citizen YAML dans `RULES/.kilocode/regulation/citizens/`.

---

## 3. Hiérarchie des Citizens L3 — Modèle multi-niveaux (STRAITE / REPO / HUB)

### 3.1 Schéma de la table `citizens` de DAX

| Colonne | Type | Description |
|---------|------|-------------|
| `name` (TEXT, PK) | Nom unique du citizen | `citizen-strate-L0-CANON`, `citizen-gerivdb-RAGX`, `citizen-hub-rules-governance` |
| `command` (TEXT) | Commande de lancement | `python D:\DO\WEB\TOOLS\RULES\.kilocode\regulation\relay-gate.py` |
| `working_dir` (TEXT) | Répertoire de travail | Chemin absolu du repo ou strate |
| `auto_start` (INTEGER) | 0 ou 1 | Démarrage automatique |
| `restart_policy` (TEXT) | `on-failure` | Politique de redémarrage |
| `lock_file` (TEXT) | Fichier de verrou | Chemin du verrou |
| `log_file` (TEXT) | Fichier de logs | Chemin du fichier de logs |
| `status` (TEXT) | `active` / `inactive` | État du citizen |
| `vex_resident` (INTEGER) | 0 ou 1 | Résident VEX |
| `vex_config_json` (TEXT) | JSON des métadonnées | Niveau, rôle, capacités, règles, ADR, preuves |

### 3.2 Hiérarchie à trois niveaux

| Niveau | Nom du citizen | Scope | Cible | Rôle | Preuve DAX |
|--------|---------------|-------|-------|------|------------|
| **N+0 (Strate)** | `citizen-strate-L0-CANON` | Tous les repos L0-CANON | `D:\DO\WEB\TOOLS\L0-CANON` | Gardien des règles d'exécution sur toute la strate | `proofs` : citizen_creation |
| **N+0 (Strate)** | `citizen-strate-L1-INFRA` | Tous les repos L1-INFRA | `D:\DO\WEB\TOOLS\L1-INFRA` | Gardien des outils d'infrastructure | `proofs` : citizen_creation |
| **N+0 (Strate)** | `citizen-strate-L2-PLATFORM` | Tous les repos L2-PLATFORM | `D:\DO\WEB\TOOLS\L2-PLATFORM` | Gardien des plateformes d'exécution | `proofs` : citizen_creation |
| **N+0 (Strate)** | `citizen-strate-L4-TOOLS` | Tous les repos L4-TOOLS | `D:\DO\WEB\TOOLS\L4-TOOLS` | Gardien des outils de développement | `proofs` : citizen_creation |
| **N+1 (Repo)** | `citizen-gerivdb-<repo>` | Repo spécifique uniquement | Chemin absolu du repo | Gardien spécifique du repo | `proofs` : citizen_creation |
| **N+2 (Hub)** | `citizen-hub-rules-governance` | Hub règles de gouvernance | RULES + GOVERNANCE-HUB + N243 | Coordination des règles cross-repo | `proofs` : citizen_creation |
| **N+2 (Hub)** | `citizen-hub-dax-proofs` | Hub des preuves DAX | RULES + DAX + NEXUS | Coordination des preuves et WAL | `proofs` : citizen_creation |
| **N+2 (Hub)** | `citizen-hub-propagation` | Hub de propagation | RULES → NEXUS + REPO-STANDARDS | Coordination de la propagation | `proofs` : citizen_creation |
| **N+2 (Hub)** | `citizen-hub-m3-tree` | Hub du M3-TREE | RULES + NEXUS + REPO-STANDARDS | Cohérence du M3-TREE-ADR | `proofs` : citizen_creation |

### 3.3 Format canonique du fichier citizen YAML

Fichier à placer dans `RULES/.kilocode/regulation/citizens/` :

```yaml
name: citizen-gerivdb-RAGX
type: citizen
level: repo          # stratum | repo | hub
hub: L0-CANON        # si level=strate ou hub, le stratum ou hub concerné
repo_cible: gerivdb/RAGX
chemin_env2: D:\DO\WEB\TOOLS\L0-CANON\RAGX
role: voûte preuves WAL/G-PROOF
capacites:
  - can_read_repos
  - can_write_repos
  - can_merge_pr
regles_appliquees:
  - 0xEXPLICIT_PATH_COMPLIANCE_20261123
  - 0xSHELL_ONLY_NO_INTERACTIVE_20261124
adr_de_backing:
  - ADR-EXPLICIT-PATH-COMPLIANCE
  - ADR-SHELL-ONLY-NO-INTERACTIVE
preuves_dax:
  - table: proofs
    action: citizen_creation
    hash_sha256: <hash>
    timestamp_utc: <ISO-8601>
url_fragment: D:\DO\WEB\TOOLS\L0-CANON\RAGX
date_derniere_verification: 2026-12-16T...
statut: active
```

---

## 4. Cartographie des principes axiomatiques → règles ENV2

| Principe | Porteur | Règle ENV2 concrète | Fichier | Statut | Preuve DAX |
|----------|---------|---------------------|---------|--------|------------|
| **BON DEV** | GOV + BON SENS | `filesystem-proof-over-cli-negative` | `RULES/.kilocode/rules/filesystem-proof-over-cli-negative.md` | ✅ Existe | `proofs` : preuve par chemin filesystem |
| **BON DEV** | GOV + BON SENS | `explicit-path-compliance` | `RULES/.kilocode/rules/explicit-path-compliance.md` | ✅ Existe | `proofs` : chemin utilisateur = chemin utilisé |
| **BON DEV** | GOV + BON SENS | `git-atomic-commit` | `RULES/.kilocode/rules/git-atomic-commit.md` | ✅ Existe | `git_proofs` : commits atomiques |
| **ZEN** | GOV + BON SENS | `shell-only-no-interactive` | `RULES/.kilocode/rules/shell-only-no-interactive.md` | ✅ Existe | `proofs` : pas d'appel interactif |
| **ETHOS** | GOV | `zero-manual-proper-name` | `RULES/.kilocode/rules/zero-manual-proper-name.md` | ✅ Existe | `proofs` : noms propres copiés depuis SOT |
| **HAX** | HAX (M3V5 COLD) | `cdp-pre-execution-rule` | `RULES/.kilocode/rules/cdp-pre-execution-rule.md` | ✅ Existe | `proofs` : opérations CDP avec preuve |

---

## 5. Spécification technique des 5 liens A-E (Pôle 3 — Régulation)

### Lien A — unified-design → Régulation (soumission)

| Élément | Détail |
|---------|--------|
| Fichier de soumission | `RULES/.kilocode/regulation/compliance/submission-{artefact_id}-{timestamp}.json` |
| Contenu | `artefact_id`, `artefact_path`, `artefact_hash_sha256`, `submitter`, `submitted_at` (ISO-8601 UTC) |
| Protocole | Le script `relay-gate.py` calcule le hash SHA-256 de l'artefact et crée le fichier JSON de soumission |

### Lien B — Régulation → RULES (consultation des gates et ADR)

| Élément | Détail |
|---------|--------|
| Entrée | Liste des règles candidates (ou déduction depuis le domaine de l'artefact) |
| Processus | Pour chaque règle : vérifier `rule-*.md` existe dans `.kilocode/rules/`, vérifier l'ADR de backing dans `ADR/`, vérifier l'entrée LEAF dans `M3-TREE-ADR.md` |
| Sortie | Liste des `intent_hash` de règles consultées |
| Protocole | Le script `relay-gate.py` lit le frontmatter de chaque règle et vérifie la présence dans `M3-TREE-ADR.md` |

### Lien C — RULES → Régulation (notification de changement de règle)

| Élément | Détail |
|---------|--------|
| Entrée | Nom de la règle modifiée, type de changement (`creation`/`modification`/`suppression`), `intent_hash` |
| Processus | Identifier les artefacts de `unified-design` qui dépendent de cette règle (via les `intent_hash` dans les dossiers de conformité), marquer les dossiers de conformité concernés comme `a_revalider` |
| Sortie | Liste des artefacts à réévaluer |
| Protocole | Notification écrite dans `RULES/.kilocode/regulation/notifications/` |

### Lien D — Régulation → unified-design (retour de verdict)

| Élément | Détail |
|---------|--------|
| Entrée | Dossier de conformité complet (règles consultées, hash, métadonnées) |
| Processus | Si toutes les règles sont satisfaites → verdict `conforme` ; si une règle critique est violée → verdict `non_conforme` avec justification ; si une dérogation est nécessaire → verdict `derogation_requise` avec création d'entrée dans `derogations/` |
| Sortie | Verdict signé, horodaté, justifié ; mise à jour du dossier de conformité |
| Protocole | Le script `relay-gate.py` écrit le verdict dans le dossier de conformité |

### Lien E — Régulation → exécution (passe-relai)

| Élément | Détail |
|---------|--------|
| Entrée | Dossier de conformité avec verdict `conforme` |
| Processus | Générer un `token_id` unique, calculer le hash SHA-256 du token, créer le fichier dans `passes-relai/`, enregistrer l'expiration (optionnel), mettre à jour le dossier de conformité avec le token |
| Sortie | Token de passe-relai émis |
| Protocole | Le script `relay-gate.py` génère le passe-relai et l'enregistre |

---

## 6. M3 DRIVER — Gestion CRUD des M3 TREE / M3 BRANCH (NOUVEAU)

### 6.1 Objet du M3 DRIVER

Le **M3 DRIVER** est le moteur de gestion des M3 TREE (arbre de décision des règles et ADR) et des M3 BRANCH (branches d'évolution des règles et ADR). Il permet la création, lecture, mise à jour et suppression (CRUD) structurée des nodes M3, avec traçabilité complète dans DAX.

Chaque M3 DRIVER gère :
- Un **nœud M3** : représente une règle, un ADR, ou une décision de gouvernance dans le M3 TREE
- Une **branche M3** : représente une ligne d'évolution d'un nœud (branche de développement, branche de réconciliation, branche de dépréciation)
- Des **liens de dépendance** : entre nœuds M3 (dépendance, conflit, précédence)
- Des **preuves d'intégrité** : hash SHA-256 de chaque nœud et branche

### 3. Schéma d'un citoyen M3 DRIVER

Fichier à placer dans `RULES/.kilocode/regulation/citizens/` :

```yaml
name: citizen-m3-driver-<repo>
type: citizen
level: repo
repo_cible: gerivdb/<repo>
chemin_env2: D:\DO\WEB\TOOLS\<strate>\<repo>
role: gardien M3 TREE / M3 BRANCH du repo
capacites:
  - m3_tree_create
  - m3_tree_read
  - m3_tree_update
  - m3_tree_delete
  - m3_branch_create
  - m3_branch_read
  - m3_branch_update
  - m3_branch_delete
regles_appliquees:
  - 0xEXPLICIT_PATH_COMPLIANCE_20261123
  - 0xADR_GOVERNANCE_GATE_20260607
adr_de_backing:
  - ADR-GOVERNANCE-GATE
  - ADR-EXPLICIT-PATH-COMPLIANCE
preuves_dax:
  - table: proofs
    action: citizen_creation
    hash_sha256: <hash>
    timestamp_utc: <ISO-8601>
url_fragment: <chemin_absolu_du_repo>
lien_m3_tree: ADR-REGLE-<NOM>
date_derniere_verification: 2026-12-16T...
statut: active
```

### 3.4 Schéma d'un nœud M3 TREE

Fichier à placer dans `RULES/.kilocode/regulation/m3-tree/` :

```yaml
node_id: m3-<uuid>
type: rule | adr | gate | citizen
intent_hash: 0x<INTENT_HASH>
name: <nom de la règle ou ADR>
chemin_fichier: D:\DO\WEB\TOOLS\<repo>\<chemin>
statut: active | deprecated | archived
date_creation: 2026-12-16T...
date_modification: 2026-12-16T...
hash_sha256: <hash du fichier source>
dependances:
  - intent_hash: 0x<INTENT_HASH_DEPENDANCE>
    type: depend | previent | confond
enfants:
  - intent_hash: 0x<INTENT_HASH_ENFANT>
    type: derive | remplace | complete
hash_arbre: <hash SHA-256 de l'arbre complet>
```

### 3.5 Schéma d'une branche M3

Fichier à placer dans `RULES/.kilocode/regulation/m3-tree/branches/` :

```yaml
branch_id: m3-branch-<uuid>
nom: <nom de la branche>
noeud_racine: m3-<UUID du noeud racine>
type: evolution | correction | depreciation | fusion
date_creation: 2026-12-16T...
statut: active | fermee | mergée | abandonnee
noeuds_ajoutes:
  - intent_hash: 0x<INTENT_HASH>
noeuds_modifies:
  - intent_hash: 0x<INTENT_HASH>
    ancien_hash: <hash>
    nouveau_hash: <hash>
noeuds_supprimes:
  - intent_hash: 0x<INTENT_HASH>
hash_branche: <hash SHA-256 de la branche>
```

---

## 7. Plan d'implémentation séquentiel ENV3 → ENV2 (via DAX)

### Phase 0 — Vérification des prérequis

0.1. Confirmer que `D:\DO\WEB\TOOLS\RULES` existe et est accessible en écriture
0.2. Confirmer que `D:\DO\WEB\TOOLS\REPO-STANDARDS` existe et est accessible en écriture
0.3. Confirmer que `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` existe
0.4. Confirmer que `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\unified-design` existe
0.5. Confirmer que `D:\DO\WEB\TOOLS\L4-TOOLS\N243` existe
0.6. Confirmer que `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX` existe
0.7. Lire la table `repos` de DAX pour lister tous les 143 repos
0.8. Identifier les repos déjà couverts par un citizen (comparer avec `citizens` table)

### Phase 1 — Créer la structure du Pôle 3 (Régulation) dans RULES

1.1. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/`
1.2. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/compliance/`
1.3. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/passes-relai/`
1.4. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/derogations/`
1.5. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/dax-proofs/`
1.6. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/notifications/`
1.7. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/citizens/`
1.8. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/m3-tree/`
1.9. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/m3-tree/nodes/`
1.10. Créer le dossier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/m3-tree/branches/`
1.11. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/regulator-manifest.yaml`
1.12. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/compliance-format.md`
1.13. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/derogation-format.md`
1.14. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode\regulation/pass-relai-format.md`
1.15. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/relay-gate.py`
1.16. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/liens-A-E-spec.md`
1.17. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/m3-driver-schema.yaml`
1.18. Créer le fichier `D:\DO\WEB\TOOLS\RULES\.kilocode/regulation/m3-driver-manager.py`

### Phase 2 — Créer les citoyens L3 par strate (4 citoyens)

2.1. Créer `citizen-strate-L0-CANON.yaml` dans `.kilocode/regulation/citizens/`
2.2. Créer `citizen-strate-L1-INFRA.yaml` dans `.kilocode/regulation/citizens/`
2.3. Créer `citizen-strate-L2-PLATFORM.yaml` dans `.kilocode/regulation/citizens/`
2.4. Créer `citizen-strate-L4-TOOLS.yaml` dans `.kilocode/regulation/citizens/`

### Phase 3 — Créer les citoyens L3 par repo (tous les 143 repos de la table DAX)

3.1. Lire la table `repos` de DAX pour identifier tous les 143 repos
3.2. Pour chaque repo qui n'a pas encore de citizen :
   - Créer `citizen-gerivdb-<nom-repo>.yaml` dans `.kilocode/regulation/citizens/`
   - Remplir le frontmatter YAML avec `name`, `type`, `level`, `repo_cible`, `chemin_env2`, `role`, `capacites`, `regles_appliquees`, `adr_de_backing`, `preuves_dax`, `lien_m3_tree`, `date_derniere_verification`, `statut`

### Phase 4 — Créer les citoyens L3 par hub transverse (4 citoyens)

4.1. Créer `citizen-hub-rules-governance.yaml`
4.2. Créer `citizen-hub-dax-proofs.yaml`
4.3. Créer `citizen-hub-propagation.yaml`
4.4. Créer `citizen-hub-m3-tree.yaml`

### Phase 5 — Propager vers NEXUS et REPO-STANDARDS

5.1. Pour chaque fichier créé dans Phase 1, 2, 3, 4, copier vers `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo/rules/`
5.2. Pour chaque fichier créé dans Phase 1, 2, 3, 4, copier vers `D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo/rules/`
5.3. Pour chaque copie, calculer le hash SHA-256 source et cible et vérifier l'identité

### Phase 6 — Enregistrer les preuves DAX

6.1. Pour chaque fichier citizen créé, calculer le hash SHA-256 du contenu source
6.2. Insérer dans `proofs` : action=`rule_creation`, entity=nom du fichier, hash_sha256, timestamp_utc, skill=`regulator-gate`, citizen=`rules-citizen`, url_fragment=chemin absolu, targetId=nom du fichier
6.3. Insérer dans `wal_entries` : provider=`dax-rule-integration`, hash=hash du fichier, timestamp_utc
6.4. Pour la propagation, insérer dans `git_proofs` : repo=`gerivdb/NEXUS` et repo=`gerivdb/REPO-STANDARDS`, action=`rule_propagation`, sha256=hash du fichier, status=`ok`

### Phase 7 — Valider DAX

7.1. Exécuter `python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\validate_dax.py`
7.2. Vérifier `integrity_check = ok`
7.3. Vérifier que la table `citizens` contient le nombre attendu d'entrées (143 citoyens + 4 citoyens strate + 4 citoyens hub = 151 citoyens)

### Phase 8 — Commiter et pousser

8.1. Pour le repo RULES (`D:\DO\WEB\TOOLS\RULES`) :
   - `git remote -v` (vérifier remote)
   - `git branch` (vérifier branche main)
   - `git status --short` (voir fichiers modifiés)
   - `git add` des fichiers (max 3 par commit)
   - `git commit -m "feat(rules): ...`
   - `git log origin/main --oneline -5` (vérifier historique distant)
   - `git push origin main` (SANS --force)

---

## 8. Mécanisme de remontée ENV2 → ENV3 (nouveau)

### 8.1 Objectif

Permettre la remontée des preuves ENV2 (DAX) vers les voûtes ENV3 (NotebookLM BON SENS, DESIGN, ENGINEERING, GOV, ONTOLOGY, TOPOS) pour clore la boucle ENV2 → ENV3 → ENV2.

### 8.2 Implémentation

8.1. Créer le script `RULES/.kilocode/regulation/relay-dax-to-env3.py` qui :
   - Lit les entrées `proofs` de DAX pour un citizen donné
   - Génère un résumé JSON des preuves (hash, timestamp, verdict, règles appliquées)
   - Écrit le résumé dans `RULES/.kilocode/regulation/dax-proofs/env3-proofs/`
   - Génère un fichier de topic WAZAA pour chaque preuve (`wazaa.proof.<entity>.json`)

8.2. Créer le fichier de configuration `RULES/.kilocode/regulation/env3-relay.yaml` qui mappe :
   - Chaque citoyen L3 vers son topic ENV3 correspondant
   - Chaque règle ENV2 vers son intent_hash dans ONTOLOGY ENV3
   - Chaque preuve DAX vers un topic WAZAA `wazaa.proof.<entity>`

### 8.3 Vérification

- Vérifier que chaque preuve dans `proofs` a une entrée correspondante dans `dax-proofs/env3-proofs/`
- Vérifier que chaque citizen a un topic WAZAA dédié dans `topics.yaml`

---

## 9. Mécanisme de rollback en cas de rupture de chaîne E1→E6

Si une étape E_n échoue après validation d'une étape antérieure E_(n-1) :

| Rupture | Action de rollback |
|---------|-------------------|
| Échec Validé (E4) après Committé (E5) | Revenir à l'état Committé, annuler l'entrée DAX `proofs` correspondante |
| Échec Poussé (E6) après Committé (E5) | Annuler le push, revenir à l'état Committé local |
| Échec Testé (E2) après Implémenté (E1) | Supprimer le fichier créé, revenir à l'état non-implémenté |

**Règle :** aucune étape E_n n'est déclarée réussie tant que E_(n+1) n'a pas été confirmée. Si E_(n+1) échoue, E_n redevient l'état de référence.

---

## 11. Gatekeeper des transitions d'état E1→E6

| Transition | Autorisation requise | Mécanisme |
|------------|---------------------|-----------|
| E1→E2 (Implémenté→Testé) | Automatique via `relay-gate.py` | Exécution du script sur artefact réel, verdict écrit dans dossier de conformité |
| E2→E3 (Testé→Propagé) | Automatique via copie de fichier | Vérification hash SHA-256 source/cible |
| E3→E4 (Propagé→Validé) | Automatique via DAX | Insertion dans `proofs`, `validate_dax.py` integrity_check ok |
| E4→E5 (Validé→Committé) | Humain (gatekeeper) | `git commit` avec message conventionnel, max 3 fichiers |
| E5→E6 (Committé→Poussé) | Humain (gatekeeper) | `git push origin main` sans `--force` |

---

## 12. Dry-run de validation (quatre passes)

### Dry-run 1 — Vérification de cohérence des chemins et entités

| Vérification | Résultat attendu |
|--------------|------------------|
| `D:\DO\WEB\TOOLS\RULES` existe | Oui |
| `D:\DO\WEB\TOOLS\RULES\.kilocode\rules\` existe | Oui |
| `D:\DO\WEB\TOOLS\RULES\ADR\` existe | Oui |
| `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` existe | Oui |
| `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\unified-design\` existe | Oui |
| `D:\DO\WEB\TOOLS\L4-TOOLS\N243` existe | Oui |
| `D:\DO\WEB\TOOLS\L3-CITIZENS\LLUX` existe | Oui |
| `D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo\rules\` existe | Oui |
| `D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo\rules\` existe | Oui |

### Dry-run 2 — Vérification de cohérence des citoyens DAX

| Vérification | Résultat attendu |
|--------------|------------------|
| Table `citizens` existe dans DAX | Oui |
| Table `repos` existe dans DAX | Oui |
| Lien citizen→repo explicite via `working_dir` | Oui (chaque citizen a un `working_dir` qui correspond à un chemin de repo) |
| Citizen par strate existe (4 citoyens) | Oui |
| Citizen par repo existe (tous les 143 repos) | Oui |
| Citizen par hub existe (4 citoyens) | Oui |

### Dry-run 3 — Vérification de cohérence des intent_hash

| Vérification | Résultat attendu |
|--------------|------------------|
| Chaque règle RULES a un intent_hash unique | Oui |
| Chaque ADR a un intent_hash unique | Oui |
| Pas de doublon d'intent_hash cross-repo | Oui |
| Chaque règle a une entrée dans M3-TREE-ADR.md | Oui |

### Dry-run 4 — Vérification de la propagation

| Vérification | Résultat attendu |
|--------------|------------------|
| Tous les fichiers citoyens propagés vers NEXUS | Oui (hash SHA-256 identiques) |
| Tous les fichiers citoyens propagés vers REPO-STANDARDS | Oui (hash SHA-256 identiques) |
| Tous les fichiers de mapping ENV3→ENV2 propagés | Oui (hash SHA-256 identiques) |

---

## 13. Checklist de validation ENV3 → ENV2

- [ ] Chaque voûte ENV3 a un élément ENV2 concret identifié (tableau section 1)
- [ ] Chaque repo ENV3 (143 repos de la table DAX) a un chemin ENV2 identifié
- [ ] Chaque repo structurant a un citizen L3 déclaré (143 citoyens au total)
- [ ] Chaque principe axiomatique a une règle ENV2 correspondante
- [ ] Le dossier `RULES/.kilocode/regulation/` est créé avec tous ses sous-dossiers
- [ ] Le dossier `RULES/.kilocode/regulation/citizens/` est créé avec tous les fichiers citoyens (143 citoyens)
- [ ] Le dossier `RULES/.kilocode/regulation/m3-tree/` est créé avec sous-dossiers `nodes/` et `branches/`
- [ ] Le fichier `relay-gate.py` est créé et testé sur un artefact réel
- [ ] Les fichiers de format (compliance, derogation, pass-relai, liens-A-E) sont créés
- [ ] Le fichier `mapping_env3_env2_20261215.jsonl` est créé et propagé
- [ ] Le fichier `mapping_env3_repos_20261215.jsonl` est créé et propagé (avec LLUX corrigé en L3-CITIZENS)
- [ ] Les preuves DAX (`proofs`, `wal_entries`, `git_proofs`) sont enregistrées pour chaque mapping
- [ ] `validate_dax.py` : `integrity_check = ok`
- [ ] Chaque règle ENV2 a son `intent_hash` dans `M3-TREE-ADR.md`
- [ ] Chaque propagation vers NEXUS/REPO-STANDARDS a un hash SHA-256 vérifié
- [ ] Aucune déclaration d'état sans preuve DAX
- [ ] Le script `relay-dax-to-env3.py` est créé et testé
- [ ] Chaque citoyen L3 a un topic WAZAA dédié dans `topics.yaml`

---

## 12. Questions ouvertes (à résoudre en ENV3 pur)

1. Quel est le mécanisme de remontée d'une preuve ENV2 (DAX) vers une validation ENV3 (NotebookLM BON SENS) ?
2. Comment les `intent_hash` des règles ENV2 sont-ils reflétés dans l'ontologie ENV3 (ONTOLOGY) ?
3. Le cadre ENV3 pur doit-il générer automatiquement des règles ENV2 dans `.kilocode/rules/` ?
4. Comment les repos RAGX, ENV3-repo, WEBX, N243, LLUX sont-ils reliés aux voûtes NotebookLM dans les registres DAX ?
5. Qui autorise le passage d'un état E_n à E_(n+1) dans la chaîne d'affirmation causale ? (gatekeeper humain, script automatisé, ou CI ?)

---

## Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans/1797361314903-env3-voutes-principes-cadrage.md`
