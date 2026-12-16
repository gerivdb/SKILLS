# Plan — Implémentation des 6 écarts ADR GOVERNANCE-HUB → règles RULES (session future)

## Objectif

Implémenter les 6 règles d'exécution manquantes dans `gerivdb/RULES` (L0-CANON) pour combler les écarts identifiés dans `ADR-MAPPING-GOVHUB-TO-RULES.md`, où des ADRs de GOVERNANCE-HUB (décisions d'architecture, N+4) n'ont pas encore de règle d'exécution correspondante (mise en œuvre, N+1).

Le plan doit être **métacohérent** : chaque règle RULES doit être liée par `intent_hash` à son ADR de backing RULES, qui doit lui-même être lié à l'ADR source GOVERNANCE-HUB. Aucune règle ne doit être créée sans son ADR, aucun ADR sans son entrée M3-TREE, aucun fichier sans sa preuve DAX, aucune propagation sans vérification de hash.

## Contexte et état actuel

### État déjà accompli (session précédente, terminés et poussés)

- 6 règles créées + 6 ADR de backing + M3-TREE-ADR.md (NODE-13) + REPO.yaml (last_audited: 2026-12-15)
- Propagation appliquée vers `NEXUS/.kilo/rules/` et `REPO-STANDARDS/.kilo/rules/` (6 fichiers chacun)
- Preuves DAX enregistrées (14 proofs, 14 wal_entries, 12 git_proofs ; `integrity_check = ok`)
- GOVERNANCE-HUB amendé (G-3/G-4) + `ADR-MAPPING-GOVHUB-TO-RULES.md` créé
- 7 commits pushés : RULES `fa3631f..3f931ee` (6 commits), GOVERNANCE-HUB `9799704c..3a80f696` (1 commit)

### Écarts à combler (6 ADRs GOVERNANCE-HUB sans règle RULES)

Le mapping `RULES/ADR/ADR-MAPPING-GOVHUB-TO-RULES.md` liste 6 écarts :

| # | ADR GOVERNANCE-HUB (source, N+4) | Règle RULES à créer (N+1) | Domaine | IntentHash source (à confirmer) |
|---|----------------------------------|---------------------------|---------|---------------------------------|
| 1 | `ADR-009-repo-content-replacement-policy.md` | `repo-content-replacement.md` | Remplacement de contenu repo (backup, suppression .git interdit sans ADR+HITL) | à lire dans le fichier |
| 2 | `ADR-092-windows-admin-privilege-requirement.md` | `windows-admin-privilege.md` | Privilège admin Windows requis | à lire dans le fichier |
| 3 | `ADR-106-nt-job-objects-cgroups-v2-windows.md` | `windows-job-objects.md` | Job objects / cgroups v2 Windows | à lire dans le fichier |
| 4 | `ADR-0215-forbidden-paths-ragx.md` | `forbidden-paths.md` | Chemins interdits pour le dépôt RAGX (Guard BRGS) | à lire dans le fichier |
| 5 | `ADR-0216-gproof-ancre-purgee.md` | `gproof-ancre-purgee.md` | Purge d'ancre gproof | à lire dans le fichier |
| 6 | `ADR-2026-07-28-018-emergency-rollback-pipeline.md` | `emergency-rollback.md` | Rollback d'urgence pipeline | à lire dans le fichier |

### Décisions d'architecture

| Décision | Choix | Justification |
|----------|-------|---------------|
| ADR de backing | Créé dans `RULES/ADR/` | Modèle établi par les 6 règles précédentes ; séparation N+4 (GOVERNANCE-HUB) / N+1 (RULES) |
| Statut des règles | `proposed` | Cohérent avec les règles précédentes créées ce jour |
| Gardien | `RULES` | Toutes les règles d'exécution RULES ont gardien RULES |
| Propagation | `push_rules_propagate.py --mode apply` | Pipeline existant, idempotent (hash SHA-256) |
| Preuves DAX | `proofs` + `wal_entries` + `git_proofs` | WAL 0x243, append-only, contrat de preuve DAX |

## PRÉ-ROUTINE — Mise à jour et création préalable (obligatoire avant toute création de règle)

Cette pré-routine prépare l'environnement pour que chaque création de règle se fasse sans friction, sans retour arrière, et avec une métacoherence garantie.

### PR-0 — Vérification de l'environnement et des pré-requis

Avant de créer le moindre fichier, exécuter ces vérifications :

1. **Vérifier que `RULES/.kilocode/rules/` existe et est accessible en écriture**
2. **Vérifier que `RULES/ADR/` existe et est accessible en écriture**
3. **Vérifier que `RULES/ADR/M3-TREE-ADR.md` existe et peut être lu/édité**
4. **Vérifier que `RULES/ADR/ADR-MAPPING-GOVHUB-TO-RULES.md` existe et peut être lu**
5. **Vérifier que `push_rules_propagate.py` est exécutable** : `python D:\DO\WEB\TOOLS\L0-CANON\RULES\scripts\push_rules_propagate.py --rule rule-raisonnement-structure.md --mode dry-run` (doit retourner OK)
6. **Vérifier que `NEXUS/.kilo/rules/` et `REPO-STANDARDS/.kilo/rules/` existent** (cibles de propagation)
7. **Vérifier que `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` existe** (pour les preuves DAX)
8. **Vérifier que `validate_dax.py` est exécutable** : `python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\validate_dax.py` (doit retourner integrity_check = ok)

Si l'une de ces vérifications échoue → STOP, corriger avant de continuer.

### PR-1 — Lecture et extraction des ADRs source GOVERNANCE-HUB

Pour chacun des 6 écarts, avant toute création :

1.a. Lire l'ADR GOVERNANCE-HUB complet dans `GOVERNANCE-HUB/ADR/<fichier>.md`
1.b. Extraire l'`intent_hash` du frontmatter de l'ADR source (obligatoire pour la référence croisée)
1.c. Extraire le `status` de l'ADR source (doit être `proposed` ou `accepted`)
1.d. Extraire l'objectif, les contraintes et les garde-fous de l'ADR source
1.e. Vérifier qu'aucune règle RULES existante ne couvre déjà ce besoin (éviter les doublons)

**Sortie de PR-1 :** un dossier de préparation par écart contenant : nom de l'ADR source, intent_hash source, objectif, contraintes, nom de la règle RULES cible, nom de l'ADR RULES cible.

### PR-2 — Génération des intent_hash uniques

Pour chaque écart, générer deux intent_hash uniques :

- Règle RULES : `0xREGLE_<NOM_EN_MAJUSCULES>_20261215`
- ADR RULES : `0xADR_REGLE_<NOM_EN_MAJUSCULES>_20261215`

**Vérification obligatoire :** aucun de ces intent_hash ne doit déjà apparaître dans `M3-TREE-ADR.md` ni dans aucun fichier `ADR/*.md` de RULES. Si doublon → choisir un autre suffixe de date ou un autre nom.

### PR-3 — Préparation du registre d'intent_hash (fichier de travail)

Créer un fichier temporaire `RULES/logs/intent_hash_registry_ecarts_20261215.jsonl` contenant, pour chaque écart :

```json
{"ecart": 1, "adr_source": "ADR-009-repo-content-replacement-policy.md", "intent_hash_source": "0x...", "regle_cible": "repo-content-replacement.md", "intent_hash_regle": "0xREGLE_REPO_CONTENT_REPLACEMENT_20261215", "adr_cible": "ADR-REGLE-REPO-CONTENT-REPLACEMENT.md", "intent_hash_adr": "0xADR_REGLE_REPO_CONTENT_REPLACEMENT_20261215"}
```

Ce fichier sert de référence pour éviter les erreurs de copier-coller pendant la création.

Si ce pré-registre n'est pas créé → STOP.

## Contraintes (règles KiloCode applicables)

- `explicit-path-compliance` / `explicit-path-preflight` : chemins fournis, pas de chemin par défaut substitutif.
- `zero-manual-proper-name` : aucun nom propre saisi manuellement, copier depuis la SOT / fichier source.
- `git-atomic-commit` : max 3 fichiers par commit, message conventionnel.
- `git-remote-safety` : vérifier remote/branche/historique avant push, pas de `--force`.
- `win32-hidden-window-enforcement` : sous-processus Windows masqués.
- `shell-only-no-interactive` : pas d'appel PowerShell interactif.
- `skills-lifecycle-governance` : frontmatter requis, pas d'auto-référence de hash.
- `adr-governance-gate` : ADR backing requis pour toute décision d'impact transverse.
- `filesystem-proof-over-cli-negative` : preuve par chemin filesystem, pas par sortie CLI négative.

## Métacoherence — Vérifications croisées obligatoires

Avant de passer à l'écart suivant, et avant tout commit, vérifier :

| Vérification | Description | Comment vérifier |
|--------------|-------------|------------------|
| MC-1 | Intent_hash unique | Aucun doublon dans `M3-TREE-ADR.md` ni `ADR/` |
| MC-2 | Lien règle→ADR | La section "Référence ADR" de chaque règle pointe vers son ADR RULES |
| MC-3 | Lien ADR→ADR source | La section "Contexte" de chaque ADR RULES cite l'ADR GOVERNANCE-HUB source |
| MC-4 | Lien ADR→M3-TREE | Chaque ADR RULES a une entrée LEAF dans `M3-TREE-ADR.md` avec le même intent_hash |
| MC-5 | Cohérence frontmatter | `type`, `status`, `date`, `intent_hash` présents et valides dans chaque fichier |
| MC-6 | Propagation vérifiée | Hash SHA-256 du fichier source = hash du fichier dans NEXUS et REPO-STANDARDS |
| MC-7 | Preuve DAX | Chaque fichier a une entrée dans `proofs` avec `hash_sha256` correspondant au fichier |
| MC-8 | Statut cohérent | Règle et ADR ont tous deux `status: proposed` |

## Tâches ordonnées par phase

### Phase PR — Pré-routine (à faire une seule fois, avant tout)

1. **PR-0** : Vérification de l'environnement et des pré-requis (8 vérifications)
2. **PR-1** : Lecture et extraction des 6 ADRs source GOVERNANCE-HUB
3. **PR-2** : Génération des 12 intent_hash uniques (6 règles + 6 ADR)
4. **PR-3** : Création du registre d'intent_hash dans `RULES/logs/intent_hash_registry_ecarts_20261215.jsonl`

### Phase 1 — Création des fichiers RULES (écart par écart)

Pour chaque écart (1 à 6) :

1.a. Créer `RULES/.kilocode/rules/rule-<nom>.md` avec frontmatter complet et section "Référence ADR"
1.b. Créer `RULES/ADR/ADR-REGLE-<NOM>.md` avec frontmatter complet et référence à l'ADR GOVERNANCE-HUB source
1.c. Vérifier MC-1 à MC-5 pour ce couple règle/ADR

### Phase 2 — Indexation M3-TREE

2.a. Ajouter une LEAF pour chaque ADR RULES dans `RULES/ADR/M3-TREE-ADR.md` (extension de NODE-13 ou nouveau NODE-14)
2.b. Vérifier MC-4 (chaque ADR a son entrée M3-TREE avec le bon intent_hash)

### Phase 3 — Propagation (lot par lot de 3 règles max)

Pour chaque lot (Lot 1 : écarts 1-2-3, Lot 2 : écarts 4-5-6) :

3.a. Exécuter `push_rules_propagate.py --rule rule-<nom>.md --mode dry-run` pour chaque règle du lot
3.b. Si tous les dry-run OK, exécuter `--mode apply` pour chaque règle du lot
3.c. Vérifier MC-6 (hash identique source/NEXUS/REPO-STANDARDS pour chaque règle du lot)

### Phase 4 — Preuves DAX (lot par lot)

Pour chaque lot :

4.a. Enregistrer dans `proofs` : action=`rule_creation`, entity=`rule-<nom>`, hash_sha256 du fichier (6 entrées par lot)
4.b. Enregistrer dans `proofs` : action=`adr_creation`, entity=`ADR-REGLE-<NOM>`, hash_sha256 du fichier (6 entrées par lot)
4.c. Enregistrer dans `wal_entries` : provider=`dax-rule-integration`, hash du fichier
4.d. Enregistrer dans `git_proofs` : action=`rule_propagation`, repo=`gerivdb/NEXUS` et `gerivdb/REPO-STANDARDS`
4.e. Exécuter `validate_dax.py` pour vérifier l'intégrité (MC-7)

### Phase 5 — Commit et push (lot par lot)

Pour chaque lot :

5.a. Vérifier `git remote -v`, `git branch`, `git log origin/main --oneline -5` (git-remote-safety)
5.b. `git add` des fichiers du lot (max 3 fichiers par commit, respecter git-atomic-commit)
5.c. `git commit -m "feat(rules): add <nom> execution rule for ADR-<source>"`
5.d. `git push origin main` (sans --force)
5.e. Vérifier MC-8 (statut cohérent après push)

## Ordre d'exécution recommandé

| Lot | Écrats | Fichiers à créer (règle + ADR) | Commits (max 3 fichiers chacun) |
|-----|--------|--------------------------------|---------------------------------|
| Lot 1 | 1, 2, 3 | `rule-repo-content-replacement.md` + `ADR-REGLE-REPO-CONTENT-REPLACEMENT.md`, `rule-windows-admin-privilege.md` + `ADR-REGLE-WINDOWS-ADMIN-PRIVILEGE.md`, `rule-windows-job-objects.md` + `ADR-REGLE-WINDOWS-JOB-OBJECTS.md` | 2-3 commits |
| Lot 2 | 4, 5, 6 | `rule-forbidden-paths.md` + `ADR-REGLE-FORBIDDEN-PATHS.md`, `rule-gproof-ancre-purgee.md` + `ADR-REGLE-GPROOF-ANCRE-PURGEE.md`, `rule-emergency-rollback.md` + `ADR-REGLE-EMERGENCY-ROLLBACK.md` | 2-3 commits |

Chaque lot suit les phases PR → 1 → 2 → 3 → 4 → 5.

## Validation finale (après tous les lots)

- [ ] Les 6 règles RULES présentes dans `RULES/.kilocode/rules/` avec frontmatter complet
- [ ] Les 6 ADR RULES présents dans `RULES/ADR/` avec frontmatter complet et section Référence ADR
- [ ] Les 6 entrées LEAF présentes dans `M3-TREE-ADR.md` avec intent_hash uniques
- [ ] Les 6 règles propagées dans `NEXUS/.kilo/rules/` et `REPO-STANDARDS/.kilo/rules/` (hash identique)
- [ ] Les preuves DAX enregistrées (12 proofs + 12 wal_entries + 12 git_proofs pour cette session)
- [ ] `validate_dax.py` : integrity_check ok
- [ ] Tous les commits pushés sans `--force`
- [ ] MC-1 à MC-8 tous vérifiés

## Questions en suspens (à résoudre avant implémentation)

- Aucune. Le modèle est établi par les 6 règles précédentes. Le plan inclut désormais une pré-routine complète et des vérifications de métacoherence. Prêt à être exécuté par un agent capable d'implémenter.

## Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans/1797361314903-gemini-env3-completion-ecarts.md`
