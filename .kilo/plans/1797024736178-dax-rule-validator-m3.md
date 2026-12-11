# Plan — Restauration et validation de dax-rule-validator + citoyens M3

**Chemin du plan :** `.kilo/plans/1797024736178-dax-rule-validator-m3.md`
**Cible :** `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax-rule-validator/`
**Base de SOT :** `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db` + `dax_sot_schema.sql`

## Contexte

Une exploration confirmée a levé une contradiction avec le récapitulatif utilisateur : le code n'a **pas** été perdu. `dax-rule-validator/` (Rust + 12 règles `.rhai`), `dax_sot.db`, `dax_sot_schema.sql`, et les 5 citoyens M3 existent déjà. Le plan cible donc l'**audit, la restauration partielle et la validation** de l'existant, plus la création de la nomenclature manquante.

## Décisions arrêtées

- **Langage :** Rust (Cargo), moteur de règles Rhai, base SQLite `dax_sot.db`.
- **Profondeur M3 :** 6 primitives (M3_DRIVER, M3_LOOP, M3_BRANCH, M3_TREE, M3_SYNAPSE, CDP_SESSION_MANAGER), 4 règles M3 (RULE-M3-BRANCH-001, RULE-M3-LOOP-002, RULE-M3-SYNAPSE-003, RULE-M3-TREE-004), 8 règles existantes (RULE-CDP-001 à RULE-PATH-008).
- **Détection de cycle M3 :** DFS coloriage blanc/gris/noir dans `validator.rs` avant toute traversée des dépendances. Règle `RULE-M3-CYCLE-005` comme coupe-circuit anti-boucle infinie (SPEC-07).
- **Codes de sortie :** 0 = toutes passées, 1 = violation, 2 = erreur fatale (DB verrouillée, fichier manquant).
- **Lieu du SOT :** `dax_sot.db` et `dax_sot_schema.sql` restent sous `.kilo/plans/` (emplacement courant des artefacts du projet).

## Tâches ordonnées

### 1. Audit de l'existant (lecture seule)
Lire le contenu complet de :
- `.kilo/plans/dax-rule-validator/Cargo.toml`, `src/main.rs`, `src/dao.rs`, `src/validator.rs`, `src/reporter.rs`, `src/rules/mod.rs`, `src/rules/*.rhai`
- `.kilo/plans/dax_sot_schema.sql`
- Inspecter `dax_sot.db` (tables, lignes, indexes, WAL mode)
- Citoyens M3 sous `L3-CITIZENS/CITIZENS/citizens/` : `m3-driver`, `m3-branch`, `m3-loop`, `m3-tree`, `m3-synapse` (CITIZEN.md, manifest.json, vex.yaml, run.ps1)

Livrable : rapport d'audit listant ce qui est cohérent, ce qui manque, ce qui est cassé.

### 2. Recréation de la nomenclature manquante
Créer (sous les répertoires cibles correspondants, strates L* valides) :
- `unified-design/NOMECLATURE-UNIFIEE.md` (vérifier existence, compléter si absent)
- `REPO-STANDARDS/REGLE-NON-COLLISION-NOMS-OUTILS.md`
- `RULES/REGLE-DESAMBIGUISATION-NOMS-OUTILS.md`
- `TOPOS/REGISTRE-NOMS-OUTILS.md`
- `ONTOLOGY/DESAMBIGUISATION-ROLE-RESPONSABILITE.md`
- `DAX/data/outils_registre.md` + table `tools_registry` dans `dax_sot.db`
- `JEVX/config/resolution-outils.json`

Livrable : 5 fichiers + 1 entrée de registre DAX + 1 config JEVX.

### 3. Peuplement et validation de `dax_sot.db`
- S'assurer que le schéma contient : `citizens`, `skills`, `rules`, `adr`, `sync_log`, `m3_primitives`, `m3_branch_mapping`, `m3_loop_session`
- Peupler : 15 citizens, 16 skills, 12 règles (8 existantes + 4 M3), 6 primitives M3
- Inscrire les 4 règles M3 avec leur logique Rhai

Livrable : `dax_sot.db` peuplé et cohérent avec `dax_sot_schema.sql`.

### 4. Compilation
Exécuter `cargo build --release` dans `.kilo/plans/dax-rule-validator/`.

Livrable : binaire `target/release/dax-rule-validator.exe` sans erreur.

### 5. Tests de validation
- 29 vérifications invariantes → code de sortie 0
- Test de violation (introduire une infraction volontaire) → code de sortie 1
- Test de cycle M3 (graphe cyclique M3_DRIVER ↔ M3_TREE) → détection par DFS coloriage, code 1

Livrable : rapport de test avec codes de sortie et hash SHA-256 + timestamp UTC.

## Risques et atténuations

| Risque | Atténuation |
|--------|-------------|
| Contradiction "perte totale" vs existant présent | Se baser sur l'audit (Tâche 1) avant toute réécriture |
| DB verrouillée (WAL, processus en arrière-plan) | Fermer les handles SQLite, utiliser `mode=ro` pour la lecture, `BEGIN IMMEDIATE` pour l'écriture |
| Faux négatif sur détection de cycle | Test explicite avec graphe cyclique connu |
| Chemin erroné pour `dax_sot.db` | Vérifier `.kilo/plans/dax_sot.db` existe avant chaque opération |

## Validation finale (Definition of Done)

- [ ] Audit de l'existant terminé, rapport produit
- [ ] 5 fichiers de nomenclature créés (ou confirmés existants)
- [ ] `dax_sot.db` peuplé : 15 citizens, 16 skills, 12 règles, 6 primitives M3
- [ ] `cargo build --release` réussit (exit 0)
- [ ] 29 vérifications passent (exit 0)
- [ ] Test de violation détecté (exit 1)
- [ ] Détection de cycle M3 fonctionne (exit 1 sur graphe cyclique)
- [ ] Preuve matérielle : hash SHA-256 + timestamp UTC pour chaque étape

## Plan file à exécuter

Une fois ce plan approuvé, un agent d'implémentation peut exécuter les tâches 1 à 5 séquentiellement en utilisant les chemins absolus indiqués ci-dessus.
