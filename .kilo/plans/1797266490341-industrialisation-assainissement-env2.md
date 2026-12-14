# Plan d'industrialisation — Assainissement, métacohérence et autopoïèse ENV2

**Généré le** : 2026-12-14T17:20:50Z  
**Auteur** : Kilo (rôle Architect)  
**Cible** : Industrialiser l'assainissement des 5 remote, la métacohérence des repos structurels, et l'autopoïèse du registre SOT dans ENV2, en s'appuyant sur l'existant (CTULU, GOVERNANCE-HUB, C:\DevTools, TOPOS, DAX, NEXUS, ARGUS, ONTOLOGY, unified-design, REPO-STANDARDS, ECOS-CLI, KIVA-CLI).

---

## 1. Constat — L'existant n'est pas du zéro

### 1.1 Infrastructure d'audit et de synchronisation déjà présente

| Répertoire | Rôle | Outils pertinents déjà présents |
|------------|------|---------------------------------|
| **CTULU** (L4-TOOLS) | Diagnostic et réparation git | `tools/audit_trix_clone.py`, `tools/branch_visualizer.py`, `tools/git_workspace_reset.py`, `engines/stub_eradicator.py`, `engines/phantom_dependency_hunter.py`, `engines/topology_consistency_guardian.py`, `skills/contract-drift-detector/`, `scripts/parse_repos.ps1`, `.githooks/` |
| **GOVERNANCE-HUB** (L0-CANON) | Gouvernance centrale, ADR, SOT | `scripts/balise.ps1` (baux swarm), `scripts/env2_sovereignty_gate.ps1`, `scripts/adr_gatekeeper.ps1`, `sot/` (sous-manifests par strate), `sot/corrections-appliquees.yaml` (146 corrections déjà appliquées), `sot/drift-patterns-registry.yaml`, `scripts/wal_audit.py`, `.githooks/` |
| **C:\DevTools** | Hub central, ECOS CLI | `bin/ecos.ps1`, `bin/ecos-audit.ps1`, `bin/ecos-registry.ps1`, `bin/ecos-sync-vibetools.ps1`, `bin/ecos_sync_validate.py`, `bin/ecos_sync_resolve.py`, `bin/ecos_sync_push.py`, `bin/ecos_sync_detect.py`, `bin/detect-untracked-cross-repo.ps1`, `bin/git-safe-commit-push.ps1`, `bin/ouroboros-audit.ps1`, `bin/routing-drift-detector.ps1`, `bin/ecos-branch-cleanup.ps1` |
| **TOPOS** (L1-INFRA) | Registre canonique ENV et topologie | `registry/repos.json`, `STRATE_REGISTRY.yaml`, `topology.yaml`, `strata_audit.py`, `scripts/apply-gitignore.ps1`, `scripts/context-check.ps1`, `scripts/wip-detector-audit.ps1` |
| **DAX** (L1-INFRA) | Registre des registres (SOT des registres) | `data/skills_database.db`, `scripts/register_devtools_root.py`, `scripts/register_devtools_inventory.py`, `scripts/register_ctulu_inventory.py`, `scripts/register_ctulu_core.py`, `scripts/register_devtools_ctulu_webx.py`, `scripts/register_self_pipeline.py`, `scripts/audit_tables.py`, `scripts/audit_repos_citizens.py`, `scripts/audit_skills_tables.py`, `scripts/gate_coherence_gen086.py`, `scripts/validate_dax.py` |
| **NEXUS** (L1-INFRA) | Registre des registres, méta-orchestrateur git | `registry/`, `bridges/`, `skills/`, `SCRIPTS/` |
| **ARGUS** (L1-INFRA) | Scanner différentiel de gaps SOT, crossref, catalogues, métacycles | `scanners/`, `runners/`, `argus_differential.json`, `atoms_registry.yaml` |
| **ONTOLOGY** (L0-CANON) | Ontologie formelle, dictionnaire canonique | `ONTOLOGY.yaml`, `ENDPOINTS.yaml`, `STRATES.xml`, `atoms/`, `bridges/` |
| **unified-design** (L0-CANON) | Meta-design, atlas des invariants architecturaux | `meta-design.yaml`, `META-DESIGN.md`, `ONTOLOGY_DECLARATION.yaml`, `atoms_registry.yaml`, `contracts/entity-startup-standard.json` |
| **REPO-STANDARDS** (L4-TOOLS) | Standards RSS v1/v2, conventions de développement | `ONTOLocal/`, `topology-report.json`, `standards/` |
| **ECOS-CLI** (L1-INFRA) | CLI unifiée | `ECOS-CLI-AUDIT.ps1`, `citizens/platform-auditor/platform-auditor.ps1`, `citizens/workspace-oracle/workspace-oracle.ps1`, `a2a-middleware/.../git-health-monitor.ps1` |
| **KIVA-CLI** (L1-INFRA) | Orchestration runtime | `tools/Invoke-EcosCli.ps1`, `tools/diagnose_ecos.ps1`, `scripts/register_ecosystem_orchestration_task.ps1` |

### 1.2 Gaps identifiés (ce qui manque)

1. **Aucun outil unifié ne compare SOT ↔ disque ↔ remote déclarés** pour détecter les écarts des 5 remote.
2. **Aucun registre unifié des repos structurels** (unified-design, REPO-STANDARDS, TOPOS, NEXUS, ARGUS, ONTOLOGY, DAX, GOVERNANCE-HUB) avec leurs interdépendances et règles de métacohérence.
3. **Aucune boucle autopoïétique** : le système ne peut pas s'auditer, se corriger et se régénérer seul.
4. **Détection des clones illégitimes hors strate L*** non automatisée (règle `clone-causal-prevention` existe mais pas d'outil d'exécution).
5. **Doublons SOT non détectés automatiquement** (ECOYSTEM x2, TOPOS x2, KG-TEST, REPOMIX-FORK avec `_duplicate_local_path`).
6. **Pas de rapport d'écarts consolidé** SOT ↔ disque ↔ remote.
7. **DAX n'est pas encore connecté à l'audit des 5 remote** : les scripts d'enregistrement existent (DevTools, CTULU) mais pas pour l'audit transversal SOT/disque/remote.

---

## 2. Objectif du plan

Produire un plan d'industrialisation qui :

1. **Audit** : compare SOT (`known_repositories.yaml` + sous-manifests `sot/*.yaml`) avec le disque (répertoires `.git` physiques) et les remote git configurés (`git remote -v`), y compris les repos structurels.
2. **Assainit** : nettoie les 5 remote déclarés, supprime/migre les clones illégitimes hors strate, résout les doublons SOT, traite les repos dormant avec chemin absent.
3. **Métacohérence structurelle** : crée un registre unifié des repos structurels (unified-design, REPO-STANDARDS, TOPOS, NEXUS, ARGUS, ONTOLOGY, DAX, GOVERNANCE-HUB) avec leurs interdépendances et règles de cohérence strate/stratum.
4. **Automatise** : transforme les tâches manuelles en scripts réutilisables, intégrés à l'existant (CTULU + GOVERNANCE-HUB + DAX + C:\DevTools).
5. **Autopoïèse / métapoïèse** : installe une boucle où le système s'audite, se corrige, se régénère et se protège (pre-commit qui rejette tout écart de métacohérence).
6. **Industrialise** : installe un pre-commit / gate d'exécution pour éviter la récurrence des écarts.

---

## 3. Repos structurels et interdépendances (métacohérence)

| Repo | Strate | Rôle structurel | Dépend de | Dépendants |
|------|--------|-----------------|-----------|------------|
| **GOVERNANCE-HUB** | L0-CANON | Gouvernance (ADR, EPIC, PRD, CITIZENS, SOT) | — | Tous |
| **unified-design** | L0-CANON | Meta-design, atlas invariants, contrats d'interface | ONTOLOGY | TOPOS, NEXUS, ARGUS |
| **REPO-STANDARDS** | L0-CANON (corrigé de L4-TOOLS) | Standards RSS v1/v2, conventions | ONTOLOGY | Tous |
| **TOPOS** | L1-INFRA (aussi L0 dans SOT) | Registre canonique ENV, topologie | GOVERNANCE-HUB | NEXUS, DAX |
| **NEXUS** | L1-INFRA (aussi L0 dans SOT) | Registre des registres, méta-orchestrateur git | BRAIN, CTULU, GOVERNANCE-HUB | DAX, ECOS-CLI |
| **ARGUS** | L1-INFRA | Scanner différentiel gaps SOT, crossref | GOVERNANCE-HUB, TOPOS | DAX |
| **ONTOLOGY** | L0-CANON | Ontologie formelle, dictionnaire canonique | — | unified-design, REPO-STANDARDS |
| **DAX** | L1-INFRA | Registre des registres (SQLite), preuves WAL 0x243 | TOPOS, NEXUS | Tous (enregistrement) |

**Règle de métacohérence** : pour chaque repo structurel, `strate == stratum` dans la SOT, `.repo-identity.yaml` / `REPO.yaml` présent à la racine, `do_not_create` respecté, et aucun doublon d'entrée pour le même `repo` ou `local_path`.

---

## 4. Périmètre et contraintes

- **Respecter `clone-causal-prevention`** : aucun clone dans `D:\DO\WEB\TOOLS\<NOM>` sans préfixe L*. Interdiction absolue.
- **Respecter `explicit-path-compliance`** : utiliser les chemins fournis, pas de déduction.
- **Respecter `hitl-clone-gate`** : tout `git clone` sur `D:\DO\WEB\TOOLS\` nécessite HITL sauf ordre explicite utilisateur.
- **Respecter `cdp-pre-execution-gate`** : si opération CDP, passer par le gate canonique.
- **Mode BDCP** : aucun accès réseau direct, tout passe par les outils locaux et les fichiers SOT locaux.
- **Slm-fragmented-approach** : une action = un outil = un résultat vérifiable. Un repo à la fois.
- **Règle autopoïèse** : toute modification de la SOT doit être accompagnée d'une preuve DAX (hash SHA-256 + timestamp UTC + WAL 0x243).

---

## 5. Tâches séquentielles (Phase 1 → Phase 5)

### Phase 1 — Audit lecture seule (écarts SOT ↔ disque ↔ remote)

| Tâche | Description | Outil existant à réutiliser | Livrable |
|-------|-------------|----------------------------|----------|
| P1.1 | Inventaire de tous les `.git` sous `D:\DO\WEB\TOOLS\` et `C:\DevTools\` | `CTULU/tools/audit_trix_clone.py`, `CTULU/scripts/parse_repos.ps1` | `inventaire-clones-locaux.json` |
| P1.2 | Extraire tous les `remote` déclarés dans `known_repositories.yaml` et sous-manifests `sot/*.yaml` (y compris repos structurels) | `GOVERNANCE-HUB/sot/` | `remote-declares-sot.json` |
| P1.3 | Pour chaque clone local, lire `git remote -v` et comparer avec le remote déclaré dans la SOT | `C:\DevTools\bin/git-safe-commit-push.ps1` (pattern) | `ecarts-remote.json` |
| P1.4 | Détecter les doublons : même `local_path` ou même `repo` déclarés plusieurs fois (ECOYSTEM x2, TOPOS x2, KG-TEST, REPOMIX-FORK) | `GOVERNANCE-HUB/sot/L4-TOOLS.yaml`, `sot/exceptions.yaml` | `doublons-sot.json` |
| P1.5 | Détecter les clones illégitimes hors strate L* (dossiers sous `D:\DO\WEB\TOOLS\<NOM>` sans préfixe L*) | Règle `clone-causal-prevention` | `clones-illegitimes.json` |
| P1.6 | Détecter les repos `dormant` avec `local_path` absent du disque | `GOVERNANCE-HUB/sot/` | `repos-dormant-chemins-absents.json` |
| P1.7 | Vérifier présence des fichiers d'identité `.repo-identity.yaml` / `REPO.yaml` à la racine de chaque clone (y compris repos structurels) | `GOVERNANCE-HUB/sot/corrections-appliquees.yaml` (146 corrections déjà faites) | `identites-manquantes.json` |
| P1.8 | Vérifier la métacohérence des repos structurels : `strate == stratum`, `do_not_create`, interdépendances | `unified-design/meta-design.yaml`, `ONTOLOGY/ONTOLOGY.yaml`, `TOPOS/STRATE_REGISTRY.yaml` | `metacohherence-structurelle.json` |

**Sortie Phase 1** : rapport d'écarts consolidé `RAPPORT-ECARTS-SOT-DISQUE-REMOTE.md` + fichiers JSON bruts.

### Phase 2 — Registre unifié des repos structurels (métacohérence)

| Tâche | Description | Outil à créer | Livrable |
|-------|-------------|--------------|----------|
| P2.1 | Créer un registre unifié des 8 repos structurels (GOVERNANCE-HUB, unified-design, REPO-STANDARDS, TOPOS, NEXUS, ARGUS, ONTOLOGY, DAX) avec leurs interdépendances, strate canonique, règles de cohérence | Nouveau fichier `sot/repos-structurels.yaml` dans GOVERNANCE-HUB | `sot/repos-structurels.yaml` |
| P2.2 | Définir les règles de métacohérence : `strate == stratum`, présence `.repo-identity.yaml` / `REPO.yaml`, `do_not_create` respecté, pas de doublon `repo`/`local_path` | Nouveau | `regles-metacohherence-structurelle.md` |
| P2.3 | Créer un script de vérification de métacohérence structurelle qui lit le registre et signale les écarts | Nouveau script `verifier-metacohherence-structurelle.ps1` | `verifier-metacohherence-structurelle.ps1` |

**Sortie Phase 2** : registre unifié des repos structurels + règles de métacohérence + script de vérification.

### Phase 3 — Priorisation et plan de nettoyage

| Tâche | Description | Priorité | Livrable |
|-------|-------------|----------|----------|
| P3.1 | Classer les écarts par criticité (P1 clones illégitimes, P2 doublons SOT, P3 remote mismatch, P4 identités manquantes, P5 métacohérence structurelle) | — | `plan-nettoyage-priorise.md` |
| P3.2 | Pour chaque écart, définir l'action corrective (supprimer, migrer, corriger remote, recréer identité, passer dormant, aligner strate/stratum) | — | `actions-correctives.md` |
| P3.3 | Valider chaque action contre `hitl-clone-gate` (si création/suppression de clone → HITL requis sauf ordre explicite) | — | `validation-hitl.md` |

**Sortie Phase 3** : plan de nettoyage séquentiel, un repo à la fois.

### Phase 4 — Exécution du nettoyage (fragmentée, un repo à la fois)

| Tâche | Description | Outil à créer/adapter | Livrable |
|-------|-------------|----------------------|----------|
| P4.1 | Supprimer/migrer les clones illégitimes hors strate (après audit du working tree, pas de suppression aveugle) | Script nouveau `nettoyer-clones-illegitimes.ps1` | `nettoyage-clones-illegitimes.log` |
| P4.2 | Résoudre les doublons SOT (garder l'entrée canonique, supprimer les doublons) | Édition manuelle des sous-manifests `sot/*.yaml` | `sot-doublons-resolus.yaml` |
| P4.3 | Corriger les 5 remote déclarés (aligner `origin` sur le remote SOT) | `git remote set-url` via script `corriger-remote.ps1` | `remote-corriges.log` |
| P4.4 | Traiter les repos dormant avec chemin absent (passer `do_not_create` ou supprimer de la SOT active) | Édition `known_repositories.yaml` | `repos-dormant-traites.md` |
| P4.5 | Créer/compléter les fichiers d'identité `.repo-identity.yaml` / `REPO.yaml` manquants (y compris repos structurels) | Script nouveau `generer-identite-repo.ps1` (s'inspirer de `GOVERNANCE-HUB/sot/corrections-appliquees.yaml`) | `identites-creees.log` |
| P4.6 | Aligner `strate == stratum` pour tous les repos structurels dans la SOT | Édition des sous-manifests `sot/*.yaml` | `strate-stratum-alignes.md` |

**Sortie Phase 4** : SOT et disques cohérents, remote alignés, identités présentes, métacohérence structurelle rétablie.

### Phase 5 — Autopoïèse et industrialisation (prévention de récurrence)

| Tâche | Description | Outil à créer | Livrable |
|-------|-------------|--------------|----------|
| P5.1 | Créer un script d'audit unifié `audit-sot-disque-remote.ps1` qui exécute P1.1 à P1.8 en une passe | Nouveau, s'appuie sur CTULU + GOVERNANCE-HUB + DAX | `audit-sot-disque-remote.ps1` |
| P5.2 | Connecter l'audit à DAX : enregistrer chaque écart comme preuve (hash SHA-256 + timestamp UTC + WAL 0x243) | Réutiliser `DAX/scripts/record_git_proof.py`, `register_self_pipeline.py` | Preuves DAX pour chaque écart détecté |
| P5.3 | Intégrer l'audit dans le pre-commit de GOVERNANCE-HUB (détecter les écarts avant commit, rejeter si métacohérence rompue) | `.githooks/pre-commit.ps1` existant à étendre | `pre-commit-audit-sot.ps1` |
| P5.4 | Créer une tâche de nettoyage périodique (cron ou balise swarm) pour détecter les nouveaux clones illégitimes et écarts de remote | `balise.ps1` existant (swarm lease) | `tache-nettoyage-periodique.ps1` |
| P5.5 | Documenter la procédure d'exécution dans GOVERNANCE-HUB (RUNBOOK autopoïétique) | `RUNBOOK-AUTOPOIESE-ENV2.md` | Documentation |
| P5.6 | Créer un script de régénération autopoïétique : à partir de la SOT, régénérer les fichiers d'identité manquants et aligner les remote | Script nouveau `regenerer-autopoietique.ps1` | `regenerer-autopoietique.ps1` |

**Sortie Phase 5** : outils industrialisés, pre-commit actif, DAX connecté, boucle autopoïétique opérationnelle, documentation.

---

## 6. Risques et garde-fous

| Risque | Mitigation |
|--------|------------|
| Suppression accidentelle d'un clone utile | Avant toute suppression, auditer le working tree (`git status --short`, `git log --oneline`). Ne jamais supprimer sans HITL si le contenu n'est pas sur main. |
| Modification de la SOT sans cohérence strate/stratum | Respecter `stratum-index.json` et `strata-enum.json`. Vérifier `strate == stratum` après édition. |
| Remote poussé sur le mauvais repo | Respecter `git-remote-safety` : vérifier `git remote -v`, `git branch`, `git log origin/main` avant push. |
| Conflit entre sous-manifests SOT et `known_repositories.yaml` | La SOT (sous-manifests par strate) est source de vérité ; `known_repositories.yaml` est l'agrégat. Toujours éditer les deux de façon cohérente. |
| Non-respect de `hitl-clone-gate` | Toute opération de clone/suppression sur `D:\DO\WEB\TOOLS\` doit être validée HITL sauf ordre explicite utilisateur. |
| Rupture de la boucle autopoïèse (pas de preuve DAX) | Toute modification de la SOT doit produire une entrée DAX `proofs` + `wal_entries` (WAL 0x243). |

---

## 7. Livrables finaux

1. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\RAPPORT-ECARTS-SOT-DISQUE-REMOTE.md` (Phase 1)
2. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\repos-structurels.yaml` (Phase 2.1)
3. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\regles-metacohherence-structurelle.md` (Phase 2.2)
4. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\verifier-metacohherence-structurelle.ps1` (Phase 2.3)
5. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\reports\PLAN-NETTOYAGE-PRIORISE.md` (Phase 3)
6. Logs d'exécution Phase 4 (nettoyage, correction remote, identités, alignement strate/stratum)
7. `D:\DO\WEB\TOOLS\L4-TOOLS\CTULU\scripts\audit-sot-disque-remote.ps1` (Phase 5.1)
8. Preuves DAX pour chaque écart détecté (Phase 5.2)
9. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\.githooks\pre-commit-audit-sot.ps1` (Phase 5.3)
10. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\tache-nettoyage-periodique.ps1` (Phase 5.4)
11. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\RUNBOOK-AUTOPOIESE-ENV2.md` (Phase 5.5)
12. `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\scripts\regenerer-autopoietique.ps1` (Phase 5.6)

---

## 8. Prochaine étape

Exécuter la Phase 1 (audit lecture seule) pour produire l'inventaire des écarts. Cela ne modifie aucun fichier, uniquement lecture. Le script s'appuiera sur CTULU, GOVERNANCE-HUB et DAX existants.

Le plan est prêt pour implémentation. Voulez-vous que je commence par la Phase 1 maintenant ?