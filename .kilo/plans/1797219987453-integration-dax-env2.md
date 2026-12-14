# Plan d'approfondissement — Intégration complète de DAX L1-INFRA au processus ENV2

**Chemin du plan** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\1797219987453-integration-dax-env2.md`
**Date** : 2026-12-14
**Statut** : Prêt pour implémentation (agent Act)
**Lien** : fait suite au plan `1797214503001-correction-trois-dettes-gouvernance.md` (dettes C1, C2, script résolues — strate-guard --strict → exit 0, index-drift-detector → exit 0)

---

## Contexte

DAX (L1-INFRA) est le registre des registres de l'écosystème ENV2. Il existe à `D:\DO\WEB\TOOLS\L1-INFRA\DAX` avec un `REPO.yaml` conforme (strate L1-INFRA, version 1.0.0, status active). Il est référencé dans `GOVERNANCE-HUB/sot/L1-INFRA.yaml` et cité dans `GOVERNANCE-HUB/citizens.yaml`.

État actuel de la base `skills_database.db` :
- 50+ tables, 1109 entités, 143 repos, 92 citizens, 2529 proofs, 64 wal_entries
- Tables `pipelines`, `pipeline_steps`, `supply_chain` à 0 lignes
- Aucun citizen VEX déclaré pour DAX lui-même
- Pas de consommation de `stratum-index.json` par DAX
- Pas de lien explicite DAX ↔ strate-guard / index-drift-detector

---

## Objectif

Intégrer DAX L1-INFRA comme pivot de gouvernance ENV2 complet : enregistrement en tant que citizen VEX, consommation du stratum-index, activation des pipelines, et traçabilité unifiée des preuves ENV2.

---

## Tâches ordonnées

### T1 — Enregistrer DAX comme citizen VEX
**Chemin** : `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml`
**Action** : Ajouter une entrée `dax-citizen` dans `vex.yaml` avec :
- `name: dax-citizen`
- `type: citizen`
- `command: python scripts/register_self_pipeline.py` (ou script dédié)
- `working_dir: D:\DO\WEB\TOOLS\L1-INFRA\DAX`
- `auto_start: false`
- `restart_policy: on-failure`
- `max_restarts: 3`
- `lock_file: D:\DO\WEB\TOOLS\L1-INFRA\DAX\.kilo/locks/dax-citizen.lock`
- `log_file: D:\DO\WEB\TOOLS\L1-INFRA\DAX\logs/dax-citizen.log`
- `health_check: python validate_dax.py`

**Critère de succès** : `vex-citizen-enroller` valide l'entrée sans erreur.

---

### T2 — Brancher DAX sur stratum-index.json
**Chemin** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\dax_stratum_sync.py` (créer)
**Action** : Créer un script qui :
1. Lit `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\sot\stratum-index.json`
2. Pour chaque entrée avec `stratum: L1-INFRA`, vérifie la cohérence avec les tables `repos` et `strates` de DAX
3. Signale les écarts (dépôts dans l'index absents de DAX, ou inversement)
4. Écrit un rapport dans `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\stratum-sync-<timestamp>.json`

**Critère de succès** : Script exécute sans erreur, rapport généré, écarts listés (si aucun → rapport vide).

---

### T3 — Activer les tables pipelines et supply_chain
**Chemin** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\dax_pipeline_init.py` (créer)
**Action** : Créer un script qui :
1. Initialise la table `pipelines` avec les pipelines ENV2 (strate-guard, index-drift-detector, gate_coherence_gen086)
2. Initialise `pipeline_steps` avec les étapes de chaque pipeline
3. Initialise `supply_chain` avec les dépendances inter-repos ENV2 (LLUX → NEXUS → CURX → DAX)
4. Popule `ax_causality_chain` avec les liens causaux ENV2

**Critère de succès** : `pipelines` > 0 lignes, `pipeline_steps` > 0 lignes, `supply_chain` > 0 lignes.

---

### T4 — Traçabilité unifiée des preuves ENV2 dans DAX
**Chemin** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\dax_proof_aggregator.py` (créer)
**Action** : Créer un script qui :
1. Agrège les proofs CDP (table `proofs`, 2529 entrées)
2. Corréle avec `git_proofs` (70 entrées) et `record_cdp_proof.py`
3. Génère un rapport de traçabilité ENV2 dans `D:\DO\WEB\TOOLS\L1-INFRA\DAX\reports\env2-proof-trace-<timestamp>.json`
4. Vérifie que chaque proof a un `targetId`, `sha256`, `timestamp_utc`, `skill`, `citizen`, `url_fragment`

**Critère de succès** : Rapport généré, toutes les proofs ENV2 ont les champs requis non nuls.

---

### T5 — Validation finale d'intégration
**Action** : Exécuter la séquence de validation :
1. `strate-guard --strict` → exit 0 (déjà OK, vérifier pas de régression)
2. `index-drift-detector` → exit 0 (déjà OK, vérifier pas de régression)
3. `python validate_dax.py` → exit 0
4. Vérifier que `dax-citizen` apparaît dans la table `citizens` de DAX
5. Vérifier que `pipelines` et `supply_chain` sont peuplées

**Critère de succès** : Toutes les commandes retournent exit 0, DAX est enregistré comme citizen, pipelines activés.

---

## Ordre d'implémentation recommandé

| Ordre | Tâche | Dépendance |
|-------|-------|------------|
| 1 | T1 — Enregistrer DAX comme citizen VEX | — |
| 2 | T2 — Brancher DAX sur stratum-index.json | T1 |
| 3 | T3 — Activer pipelines et supply_chain | T1, T2 |
| 4 | T4 — Traçabilité unifiée des preuves | T1, T2, T3 |
| 5 | T5 — Validation finale d'intégration | T1, T2, T3, T4 |

---

## Preuves matérielles attendues (fin de plan)

- `D:\DO\WEB\TOOLS\L3-CITIZENS\VEX\vex.yaml` contient l'entrée `dax-citizen` ✅
- `D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\dax_stratum_sync.py` créé et exécutable ✅
- `D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\dax_pipeline_init.py` créé et exécutable ✅
- `D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\dax_proof_aggregator.py` créé et exécutable ✅
- `strate-guard --strict` → exit 0 ✅
- `index-drift-detector` → exit 0 ✅
- `python validate_dax.py` → exit 0 ✅
- Table `citizens` de DAX contient `dax-citizen` ✅
- Tables `pipelines`, `pipeline_steps`, `supply_chain` > 0 lignes ✅

---

## Notes

- Respecter la règle `explicit-path-compliance` : tous les chemins doivent être absolus et explicites.
- Respecter la règle `shell-only-no-interactive` : pas de `pwsh -Command` ni `pwsh -File`, utiliser `cmd /c` ou `bash -c`.
- Respecter la règle `git-atomic-commit` : un commit par livrable atomique, max 3 fichiers par commit.
- DAX est déjà dans le SOT (`L1-INFRA.yaml`, ligne 394-415) — pas de modification SOT requise.
- Les 3 dettes précédentes (C1, C2, script) sont résolues et ne bloquent pas ce plan.
