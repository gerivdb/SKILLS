# Plan — Complétion des ADR et règles RULES (L0-CANON) + délimitation GOVERNANCE-HUB/RULES + intégration DAX

## Objectif

1. Couvrir dans le dépôt `gerivdb/RULES` (L0-CANON) les principes de raisonnement et de conduite exprimés dans les règles Gemini pour ENV3 non encore adressés.
2. Délimiter les responsabilités entre `GOVERNANCE-HUB` (gouvernance suprême, N+4) et `RULES` (lieutenant L0, règles d'exécution, N+1) afin de désambiguïrer qui détient quoi.
3. Intégrer le concours de DAX (registre des registres, preuves matérielles, tables `proofs`/`wal_entries`/`git_proofs`) pour l'enregistrement traçable des nouvelles règles et ADR.

## État d'avancement (déjà accompli)

| Élément | Statut | Preuve |
|---------|--------|--------|
| 6 règles créées dans `RULES/.kilocode/rules/` | ✅ Fait | `rule-raisonnement-structure.md`, `rule-conduite-reponse.md`, `rule-preuve-et-fait.md`, `rule-obstacle-environnement.md`, `rule-memoire-notes.md`, `rule-lecture-externe.md` |
| 6 ADR de backing créés dans `RULES/ADR/` | ✅ Fait | `ADR-REGLE-RAISONNEMENT-STRUCTURE.md`, `ADR-REGLE-CONDUITE-REPONSE.md`, `ADR-REGLE-PREUVE-ET-FAIT.md`, `ADR-REGLE-OBSTACLE-ENVIRONNEMENT.md`, `ADR-REGLE-MEMOIRE-NOTES.md`, `ADR-REGLE-LECTURE-EXTERNE.md` |
| `M3-TREE-ADR.md` mis à jour (NODE-13, LEAF-44 à LEAF-49) | ✅ Fait | intent_hash uniques, gardien RULES |
| `REPO.yaml` mis à jour (`last_audited: 2026-12-15`) | ✅ Fait | |
| Propagation appliquée vers `NEXUS/.kilo/rules/` | ✅ Fait | 6 fichiers présents, hash SHA-256 vérifiés |
| Propagation appliquée vers `REPO-STANDARDS/.kilo/rules/` | ✅ Fait | 6 fichiers présents, hash SHA-256 vérifiés |
| Logs de propagation JSONL | ✅ Fait | `RULES/logs/push_rules_propagate.jsonl` |

## Audit de délimitation — GOVERNANCE-HUB vs RULES

### Constat

- `GOVERNANCE-HUB` (N+4, L0-CANON) : single source of truth de la gouvernance (ADR, PRD-MOC, INTENT, EPIC, SOT `known_repositories.yaml`, gates ADR).
- `RULES` (N+1, L0-CANON) : SOT des règles d'exécution KiloCode ENV2, déclaration `role: referentiel_regles_execution`, `profil: CRITICAL`, `layer: N+1`.
- Règle `governance-hub-primary-l0.md` (active, G-4) déclare que les règles globales résident dans `GOVERNANCE-HUB/.kilocode/rules/` → contradiction avec le statut de RULES comme SOT des règles d'exécution.

### Modèle cible (délibération claire)

| Domaine de responsabilité | Propriétaire | Justification |
|---------------------------|--------------|---------------|
| Gouvernance suprême (ADR constitution, PRD-MOC, INTENT, EPIC, SOT registre) | GOVERNANCE-HUB (N+4) | Subordonné N+1 ne détient pas le SOT suprême |
| Règles d'exécution KiloCode (chemins, shell, sécurité, preuve, CDP, raisonnement, conduite) | RULES (N+1) | Lieutenant L0, SOT déclaré, propagation vers NEXUS/REPO-STANDARDS |
| Gates de gouvernance (adr_gatekeeper, env2_sovereignty_gate) | GOVERNANCE-HUB | Mécanismes de contrôle transversal appliqués à RULES |
| Ponts et coordination inter-repos | GOVERNANCE-HUB | Source du bridge `l0-canon-coordination` |
| Propagation des règles d'exécution | RULES → NEXUS, REPO-STANDARDS | Via `push_rules_propagate.py` |

### Actions de réaménagement recommandées (en suspens)

1. Amender `governance-hub-primary-l0.md` (G-4) : les règles d'exécution sont créées en premier dans RULES ; seules les règles de gouvernance transversale restent dans GOVERNANCE-HUB.
2. Identifier les ADRs de GOVERNANCE-HUB purement "règles d'exécution" à migrer/dupliquer vers RULES.
3. Clarifier la dépendance : les ADRs de RULES référencent explicitement les ADRs de GOVERNANCE-HUB (déjà fait partiellement dans M3-TREE-ADR.md).
4. Vérifier que `l0-canon-coordination` dans `BRIDGES.yaml` inclut bien RULES avec un rôle clair (déjà présent comme cible).

## Intégration DAX (registre des registres)

### Rôle de DAX dans ce plan

DAX (`gerivdb/DAX`, L1-INFRA) est le registre des registres. Il héberge `skills_database.db` (WAL 0x243) avec les tables `proofs`, `wal_entries`, `git_proofs`. Chaque opération de création/propagation de règle doit y laisser une preuve matérielle.

### Schéma pertinent (lu depuis `init_skills_database.sql`)

- `proofs` : `action`, `entity_name`, `hash_sha256`, `timestamp_utc`, `exit_code`, `files_modified`, `details`, `targetId`, `skill`, `citizen`, `url_fragment`
- `wal_entries` : `entry_id`, `provider`, `hash`, `text`, `is_complete`, `message_count`, `timestamp_utc`, `url`, `created_utc`
- `git_proofs` : `repo`, `branch`, `action`, `sha256`, `timestamp_utc`, `skill`, `citizen`, `status`, `details`, `proof_id`

### Contrat de preuve DAX (lu depuis `record_cdp_proof.py`)

Champs non nuls : `targetId`, `sha256`, `timestamp_utc`, `skill`, `citizen`, `url_fragment`. Écriture append-only (WAL 0x243), préflight hash SHA-256 pour éviter les doublons.

### Tâches DAX à accomplir

| # | Tâche DAX | Détail |
|---|-----------|--------|
| D-1 | Enregistrer dans `proofs` la création de chaque règle (6 entrées) | action=`rule_creation`, entity=`rule-<nom>`, hash_sha256 = hash du fichier, skill=`rules-lifecycle`, citizen=`rules-citizen` |
| D-2 | Enregistrer dans `proofs` la création de chaque ADR (6 entrées) | action=`adr_creation`, entity=`ADR-REGLE-<NOM>`, hash_sha256 = hash du fichier |
| D-3 | Enregistrer dans `proofs` la mise à jour de `M3-TREE-ADR.md` | action=`m3tree_update`, entity=`M3-TREE-ADR.md` |
| D-4 | Enregistrer dans `proofs` la mise à jour de `REPO.yaml` | action=`repo_yaml_update`, entity=`REPO.yaml` |
| D-5 | Enregistrer dans `git_proofs` la propagation vers NEXUS et REPO-STANDARDS | action=`rule_propagation`, repo=`gerivdb/NEXUS` et `gerivdb/REPO-STANDARDS` |
| D-6 | Enregistrer dans `wal_entries` les événements ci-dessus | provider=`dax_rule_integration`, hash = hash du fichier/événement |
| D-7 | Valider l'intégrité DAX après enregistrement | `validate_dax.py` (PRAGMA integrity_check, comptage des tables) |

### Fournisseur DAX

`provider` : `dax-rule-integration` (à déclarer si absent du registre `registre-integrations-dax.yaml`).

Citoyen DAX concerné : `rules-citizen` (déjà présent dans le registre DAX).

## Contraintes (règles KiloCode applicables)

- `explicit-path-compliance` / `explicit-path-preflight` : utiliser les chemins fournis, pas de chemin par défaut substitutif.
- `no-double-charge` : exécuter directement, ne pas retourner la charge à l'utilisateur.
- `zero-manual-proper-name` : aucun nom propre saisi manuellement, copier depuis la SOT / fichier source.
- `git-atomic-commit` : un commit par livrable, max 3 fichiers, message conventionnel.
- `git-remote-safety` : vérifier remote/branche avant tout push, pas de `--force` sans vérification.
- `win32-hidden-window-enforcement` : tout sous-processus Windows masqué (CREATE_NO_WINDOW / -WindowStyle Hidden).
- `shell-only-no-interactive` : pas d'appel interactif (pwsh/powershell -File/-Command interdit, wrapper cmd /c ou bash).
- `skills-lifecycle-governance` : frontmatter requis (type, status, date, intent_hash), pas d'auto-référence de hash, preuve fraîche.
- `adr-governance-gate` : toute décision d'impact transverse nécessite un ADR backing.
- `filesystem-proof-over-cli-negative` : la sortie CLI n'est jamais une preuve négative ; preuve par chemin filesystem.
- `cdp-pre-execution-gate` : si opération CDP, passer par le cockpit canonique + `record_cdp_proof.py` (non applicable ici, pas d'opération CDP dans ce plan).

## Données de flux

- Entrée : texte des règles Gemini ENV3, audit des règles/ADR existants, audit GOVERNANCE-HUB vs RULES, schéma DAX.
- Sortie : 12 fichiers créés (6 règles + 6 ADR), 2 fichiers mis à jour (M3-TREE-ADR.md, REPO.yaml), 12 fichiers propagés (6 × 2 cibles), preuves DAX enregistrées.
- Pas d'accès réseau externe requis (tout est local, pas de `gh`, pas de GitHub Actions, pas de navigateur).

## Modes de défaillance et atténuations

| Risque | Atténuation |
|--------|-------------|
| Doublon d'`intent_hash` cross-repo | Vérifier l'unicité dans `M3-TREE-ADR.md` et `ADR/` avant création |
| Conflit avec une règle existante | Relire les règles voisines pour éviter la redondance |
| Échec de propagation vers une cible | `push_rules_propagate.py` en dry-run d'abord ; apply seulement si les cibles sont accessibles |
| Échec d'enregistrement DAX | Vérifier l'existence de `skills_database.db`, exécuter `validate_dax.py`, rollback en cas d'erreur |
| Règle placée au mauvais endroit | Placer dans `.kilocode/rules/` (source du pipeline de propagation), nom `rule-*.md` |

## Rollout / migration

- Aucune modification destructive : création de fichiers uniquement.
- Les règles existantes ne sont pas modifiées.
- Propagation idempotente (hash SHA-256, écriture uniquement si le contenu diffère).
- Écritures DAX append-only (WAL 0x243), aucun écrasement.
- Retour arrière possible par suppression des fichiers créés + régénération de `M3-TREE-ADR.md` + suppression des entrées DAX correspondantes.

## Plan de validation

1. Relire chaque fichier créé (frontmatter valide : `type: RULE` ou `type: ADR`, `status`, `date`, `intent_hash` ; section "Référence ADR" en fin).
2. Vérifier l'unicité de chaque `intent_hash` (pas de doublon dans `M3-TREE-ADR.md` ni `ADR/`).
3. Vérifier qu'aucun mot propre n'est saisi manuellement (copié depuis SOT / source).
4. Confirmer la présence des 6 règles dans `NEXUS/.kilo/rules/` et `REPO-STANDARDS/.kilo/rules/`.
5. Exécuter `validate_dax.py` pour vérifier l'intégrité de `skills_database.db` après enregistrement des preuves.
6. Vérifier que chaque preuve DAX contient les champs obligatoires du contrat (`targetId`, `sha256`, `timestamp_utc`, `skill`, `citizen`, `url_fragment`).

## Tâches ordonnées

### Déjà accomplies
1. Créer `rule-raisonnement-structure.md` + `ADR-REGLE-RAISONNEMENT-STRUCTURE.md`
2. Créer `rule-conduite-reponse.md` + `ADR-REGLE-CONDUITE-REPONSE.md`
3. Créer `rule-preuve-et-fait.md` + `ADR-REGLE-PREUVE-ET-FAIT.md`
4. Créer `rule-obstacle-environnement.md` + `ADR-REGLE-OBSTACLE-ENVIRONNEMENT.md`
5. Créer `rule-memoire-notes.md` + `ADR-REGLE-MEMOIRE-NOTES.md`
6. Créer `rule-lecture-externe.md` + `ADR-REGLE-LECTURE-EXTERNE.md`
7. Mettre à jour `M3-TREE-ADR.md` (NODE-13, LEAF-44 à LEAF-49)
8. Mettre à jour `REPO.yaml` (`last_audited: 2026-12-15`)
9. Propagation appliquée vers `NEXUS/.kilo/rules/` et `REPO-STANDARDS/.kilo/rules/` (6 règles)

### Restantes (intégration DAX)
10. D-1 : Enregistrer dans `proofs` la création de chaque règle (6 entrées)
11. D-2 : Enregistrer dans `proofs` la création de chaque ADR (6 entrées)
12. D-3 : Enregistrer dans `proofs` la mise à jour de `M3-TREE-ADR.md`
13. D-4 : Enregistrer dans `proofs` la mise à jour de `REPO.yaml`
14. D-5 : Enregistrer dans `git_proofs` la propagation vers NEXUS et REPO-STANDARDS
15. D-6 : Enregistrer dans `wal_entries` les événements ci-dessus
16. D-7 : Valider l'intégrité DAX après enregistrement (`validate_dax.py`)

### En suspens (réaménagement GOVERNANCE-HUB/RULES)
17. Amender `governance-hub-primary-l0.md` (G-4) pour séparer règles d'exécution (RULES) et règles de gouvernance (GOVERNANCE-HUB)
18. Identifier les ADRs de GOVERNANCE-HUB purement "règles d'exécution" à migrer vers RULES

## Questions en suspens

- Faut-il déclarer un nouveau fournisseur DAX `dax-rule-integration` dans `registre-integrations-dax.yaml` ?
- Le citoyen `rules-citizen` est-il le bon citoyen pour l'enregistrement des preuves de règles RULES, ou faut-il créer un citoyen dédié ?
- Les tâches 17-18 (réaménagement GOVERNANCE-HUB/RULES) sont-elles dans le périmètre de cette itération ou reportées à une session dédiée ?

## Plan file

Ce plan est enregistré à : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans/1797361314903-gemini-env3-completion.md`
