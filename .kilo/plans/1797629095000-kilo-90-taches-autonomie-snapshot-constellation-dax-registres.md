# Plan Kilo — 90 tâches — autonomie, snapshot durable, constellation, DAX, registres

**Date** : 2026-12-18
**Version** : 1.0
**Statut** : plan d'implémentation (agent Kilo, planificateur — ne modifie pas le source lui-même)
**Plan précédent** : 60 tâches terminé et prouvé ENV0 (SKILLS b9567c3, CITIZENS a8e4b7d, DAX 38845c0).
**Politique d'autonomie** : autorisation complète d'implémenter sans GO ni confirmation entre le lancement et le rapport final unique. Choix réversibles tranchés seul selon les conventions. Écarts auto-corrige dans le plan. Gates uniquement irréversibles (destruction, suppression, push, merge, schéma, coût, publication, résident, exposition) : préparer tout autour, documenter la décision en une ligne au rapport final, continuer le reste. Sauvegarde hashée avant toute écriture.
**Rapport unique final** : preuves, écarts, décisions prises seul, gates préparés, plan suivant plus long généré. Puis silence jusqu'à l'arbitrage de Geri.

---

## 0. Contexte et état des lieux (relevé frais)

### 0.1 Neuf racines T0 (T-0 à T-8)

| # | Racine | Chemin | Strate | Branche | HEAD complet | Status (mod/untrack/total/stash/wt) | Observé UTC |
|---|--------|--------|--------|---------|--------------|-------------------------------------|-------------|
| 1 | SKILLS | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` | L4-TOOLS | main | `b9567c385eff1e827c0dc055f3bc6c39c9a21fb4` | 8 / 4 / 12 / 0 / 1 | 2026-12-18T03:45:00Z |
| 2 | CITIZENS | `D:\DO\WEB\TOOLS\L3-CITIZENS` | L3-CITIZENS | main | `0a8dab94fc7b88eb793b2fb714ec4c8c908e09bb` | 48 / 91 / 139 / 6 / 6 | 2026-12-18T03:45:00Z |
| 3 | GOVERNANCE-HUB | `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB` | L0-CANON | main | `04e26e7060b8050a0204b96ceecfe03aff18d8db` | 0 / 14 / 14 / 8 / 3 | 2026-12-18T03:45:00Z |
| 4 | RULES | `D:\DO\WEB\TOOLS\L0-CANON\RULES` | L0-CANON | main | `fe0a91d43f260e485a36cda8d8c2b95ad5457185` | 0 / 44 / 44 / 0 / 1 | 2026-12-18T03:45:00Z |
| 5 | DAX | `D:\DO\WEB\TOOLS\L1-INFRA\DAX` | L1-INFRA | main | `38845c024bb7bcc877b8563b0405928d724aa97b` | 0 / 10 / 10 / 0 / 1 | 2026-12-18T03:45:00Z |
| 6 | DevTools | `C:\DevTools` | L0-INFRASTRUCTURE | main | `b27b37ab3badf73d81b50b22daa6610aa29b14b7` | 0 / 0 / 0 / 0 / 0 | 2026-12-18T03:45:00Z |
| 7 | PRIMUS | `D:\DO\WEB\TOOLS\L4-TOOLS\PRIMUS` | L4-TOOLS | main | `22621111636e31e005d7b215867a70292e59d383` | 1 / 4 / 5 / 2 / 1 | 2026-12-18T03:45:00Z |
| 8 | WEB-ROOT | `D:\DO\WEB` | L0-CANON | main | `0a8dab94fc7b88eb793b2fb714ec4c8c908e09bb` | 0 / 0 / 0 / 0 / 0 | 2026-12-18T03:45:00Z |
| 9 | WAZAA | `D:\DO\WEB\TOOLS\WAZAA` | L4-TOOLS | main | `0a8dab94fc7b88eb793b2fb714ec4c8c908e09bb` | 48 / 91 / 139 / 6 / 6 | 2026-12-18T03:45:00Z |

Source : `.kilo/cache/snapshot-regenerated-20261218T0345Z.json` (2 passes identiques, hash `169beddc…`).

### 0.2 Snapshot C718E3E8 (v2) — déjà présent, déjà hashé

| Champ | Valeur |
|-------|--------|
| Fichier snapshot | `.kilo/cache/snapshot-v2-C718E3E8-20261218T0342Z.json` |
| Hash snapshot | `c718e3e85d49e1475080f10ed1df757bbc03366af23b8bf91b8ff45e170e4a85` |
| Fichier constellation | `.kilo/cache/constellation-regeneration-C718E3E8-20261218T0342Z.json` |
| Hash constellation | `ca678aed7f23b31c37a4e395fa1905ce84d5d794f49641e47ad96427032c1574` |
| Pointeur | `.kilo/cache/snapshot-pointer.yaml` |
| Manifeste | `.kilo/cache/snapshot-manifest-20261218T0342Z.json` |
| Régénéré (pass1=pass2) | `.kilo/cache/snapshot-regenerated-20261218T0345Z.json`, hash `169beddc66351ef804e3f56e7c2df3127ed7c1f20b4310fec382b164a177a5c3` |
| Source origine | `C:\Users\GG\AppData\Local\Temp\kilo\` (déjà copié dans `.kilo/cache/`) |
| Mode résolution | `copy_from_temp_to_cache_convention` |
| Validation | `hash_verified_before_and_after_copy` |

### 0.3 Écars déjà identifiés (snapshot C718E3E8, §écarts)

1. `deux_tables_DAX_definitions_differentes` — 16 entités GOVERNANCE-HUB contre 0 dans `dax_entities_unified`
2. `doublon_ID_SKILLS_EPIC-SKILLS-AGENTIC-004`
3. `RM-04_a_RM-07_deduits_non_confirmes`
4. `REPLACE_TS_git_proofs_timestamp`
5. `clone_hors_strate_SKILLS_deux_emplacements`

### 0.4 Écars constellation (snapshot C718E3E8)

- DAX et NEXUS sans entités dans `dax_entities_unified` (0)
- GOVERNANCE-HUB : 8 stashes, 3 worktrees, 14 non suivis
- DevTools : 665 changements (663 non suivis + 2 modifiés)
- clone SKILLS hors strate (`D:\DO\WEB\TOOLS\SKILLS` vs `L4-TOOLS\SKILLS`)
- doublon ID SKILLS `EPIC-SKILLS-AGENTIC-004`

### 0.5 Compteurs constellation déjà mesurés (constellation-counts-20261218T0345Z)

- Total épics : 201, roadmaps : 48, tâches : 36
- SKILLS : 26 épics, 8 roadmaps, 3 tâches
- GOVERNANCE-HUB : 107 épics, 25 roadmaps, 5 tâches
- DAX : 0 épics, 0 roadmaps, 0 tâches
- WAZAA : bonus, racine T0, pas pilote RM-

### 0.6 Référentiels

- SKILLS REGISTRY : `REGISTRY.yaml`, `total_skills` = 665 (disk_scan, `2026-12-18T02:58:00Z`)
- SKILLS MANIFEST : `MANIFEST.json`, `skillsCount` = 174
- CITIZENS.yaml (L3-CITIZENS/CITIZENS) : `total` 188, `active` 109, `planned` 79 (`2026-11-10`) — à recalculer (cible 261 / 61 orphelins)
- DAX DB : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db` (+ backups `.bak.20261214*`)
- SOT : `gerivdb/GOVERNANCE-HUB/known_repositories.yaml`

### 0.7 Règles de preuve applicables (toutes les tâches)

- Recalcul sur source actuelle, jamais copie d'un rapport antérieur.
- Hash SHA-256, commit, exit code, test positif et négatif.
- ingestion ≠ validité ≠ verdict ≠ preuve.
- Introuvable à l'emplacement cherché ≠ inexistant : chercher par deux routes indépendantes avant de conclure.
- Contenu unique détecté = conservé.
- Aucune définition inventée : écart nommé, plan poursuivi.
- Commits locaux autorisés quand les tests passent, un commit atomique par repo et par sujet ; aucun push.

---

## Phase A — État prouvé et snapshot durable (tâches 1-10)

### T-1 — Relevé frais des 9 racines T0

**Objectif** : Branche, HEAD complet, status porcelain=v2 non tronqué, stash, worktrees pour chacune des 9 racines. Comparer aux HEAD prouvés ENV0 et nommer tout écart daté.

**Entrées** : les 9 racines du tableau 0.1.
**Sortie** : fichier `.kilo/cache/t-1-relief-9-racines-YYYYMMDDTHHMMZ.json` avec pour chaque racine : nom, chemin, strate, branche, HEAD complet, `git status --porcelain=v2` intégral, `git stash list`, `git worktree list`, observé UTC.
**Preuve** : `git log -1 --format=%H` + `git status --porcelain=v2` + `git stash list` + `git worktree list` par racine.
**Écart attendu** : DAX HEAD `d1c70700` (C718E3E8) → `38845c02` (actuel) daté 2026-12-18 ; TOPOS/NEXUS/REPO-STANDARDS/unified-design sortent du périmètre 9 racines ; RULES/DevTools/PRIMUS/WEB-ROOT/WAZAA entrent.

---

### T-2 — Vérifier SKILLS : 665 entrées REGISTRY, MANIFEST 174, sans doublon

**Objectif** : Recomptage indépendant du générateur (méthode A : glob `skills/**/SKILL.md` ; méthode B : lecture `REGISTRY.yaml` + `MANIFEST.json`). Expliquer tout écart avec 665 / 174.

**Test négatif** : réinjecter un doublon en copie (fichier `SKILL.md` dupliqué sous un autre nom dans une copie de travail), le détecteur doit le voir. Supprimer la copie après test.

**Sortie** : `.kilo/cache/t-2-skills-comptage-YYYYMMDDTHHMMZ.json` avec compteur méthode A, compteur méthode B, compteur REGISTRY, compteur MANIFEST, écarts, résultat test négatif (pass/fail), hash du fichier de test doublon.
**Règle** : aucun doublon toléré. Si doublon trouvé → défaut nommé, pas d'épisode.

---

### T-3 — Vérifier CITIZENS : 261 entrées, dont 61 orphelins déclarés

**Objectif** : Chaque entrée pointe vers un chemin existant ou est marquée introuvable avec les deux routes de recherche.

**Méthode** : 
- Route 1 : lecture directe `CITIZENS.yaml` + résolution `path` par `Test-Path`.
- Route 2 : recherche par `id` dans l'arborescence `citizens/` (glob `citizens/*/` + `vex.yaml` / `SKILL.md` / `run.py`).
**Sortie** : `.kilo/cache/t-3-citoyens-261-YYYYMMDDTHHMMZ.json` : total, orphelins (id, statut, chemin, résolu route1, résolu route2, statut final existant/introuvable).
**Preuve** : pour chaque orphelin, la deux routes sont consignées. Aucun pointeur cassé laissé sans statut explicite.

---

### T-4 — Vérifier DAX : 8 roadmaps, RM-01 à RM-07 plus GeriCode, IDs uniques, aucun lien pendant

**Objectif** : Inventorier les 8 roadmaps DAX, confirmer IDs uniques (RM-01…RM-07 + GeriCode), vérifier qu'aucun lien n'est pendant (chaque ID résolu vers une source primaire).

**Sortie** : `.kilo/cache/t-4-dax-roadmaps-8-YYYYMMDDTHHMMZ.json` : liste 8 roadmaps avec ID, chemin, hash SHA-256, statut lien (résolu/pendant), source primaire consultée.
**Preuve** : hash de chaque fichier roadmap + résultat de résolution.

---

### T-5 — Récupérer le snapshot v2 C718E3E8 et la régénération constellation depuis Temp ; vérifier leurs hash avant tout déplacement

**Objectif** : Confirmer que les fichiers issus de Temp (`C:\Users\GG\AppData\Local\Temp\kilo\`) sont bien ceux désormais dans `.kilo/cache/`, en comparant les hash.

**Vérification** :
- `snapshot-v2-C718E3E8-20261218T0342Z.json` = `c718e3e85d49e1475080f10ed1df757bbc03366af23b8bf91b8ff45e170e4a85`
- `constellation-regeneration-C718E3E8-20261218T0342Z.json` = `ca678aed7f23b31c37a4e395fa1905ce84d5d794f49641e47ad96427032c1574`
- Manifeste `snapshot-manifest-20261218T0342Z.json` cohérent (src → dst, hash avant/après copie).
**Sortie** : `.kilo/cache/t-5-recup-temp-hash-YYYYMMDDTHHMMZ.json` : hash source Temp, hash destination cache, comparaison OK/KO, manifeste daté.

---

### T-6 — Déposer snapshot et constellation hors Temp, emplacement conforme aux conventions

**Objectif** : Les fichiers sont déjà dans `.kilo/cache/` (convention `.kilo/cache/` sous le repo SKILLS, strate L4-TOOLS). Consigner l'emplacement choisi, avec manifeste daté : sources, HEAD, hash, mode de résolution et de validation de chaque pointeur.

**Décision tranchée seule** : emplacement `.kilo/cache/` du repo SKILLS (dé facto convention en vigueur, confirmé par `snapshot-pointer.yaml`). Pas de copie concurrente.
**Sortie** : `.kilo/cache/t-6-depot-snapshot-constellation-YYYYMMDDTHHMMZ.json` : chemin final, sources, HEAD des 9 racines, hash snapshot/constellation/manifest, mode résolution, mode validation, pointeur déclaré dans `snapshot-pointer.yaml`.

---

### T-7 — Régénérer le snapshot depuis les sources actuelles, deux passes, hash identique exigé

**Objectif** : Régénérer un snapshot v2 à partir des sources actuelles (9 racines T0), en deux passes indépendantes. Hash identique exigé entre pass1 et pass2. Tout écart = défaut à corriger dans le plan.

**Méthode** : script de génération déterministe (lecture git log/HEAD/status par racine, sérialisation JSON triée, hash SHA-256). Deux exécutions séparées.
**Sortie** : `.kilo/cache/t-7-regeneration-snapshot-YYYYMMDDTHHMMZ.json` : pass1_hash, pass2_hash, identique (oui/non), écart s'il y a lieu, chemin des fichiers générés.
**Critère d'acceptation** : `pass1_hash == pass2_hash`. Sinon → défaut nommé, correction avant de poursuivre.

---

### T-8 — Diff snapshot régénéré contre C718E3E8

**Objectif** : Comparer le snapshot régénéré (T-7) contre C718E3E8. Chaque différence expliquée par un changement daté ou classée défaut.

**Sortie** : `.kilo/cache/t-8-diff-c718e3e8-vs-regene-YYYYMMDDTHHMMZ.json` : liste des différences (champ, valeur C718E3E8, valeur régénérée, explication datée ou "défaut"), écart HEAD DAX (`d1c70700` → `38845c02`), écart nombre de racines (7 → 9).

---

### T-9 — Commit local du dépôt durable si versionné, sinon consigner pourquoi

**Objectif** : Si le repo d'accueil (SKILLS) est versionné, committer localement le snapshot + constellation + manifeste. Sinon, consigner pourquoi dans le rapport.

**Contrainte** : un commit atomique par repo et par sujet. Aucun push. Sauvegarde hashée avant écriture (copie `.bak` hashée des fichiers touchés).
**Sortie** : `.kilo/cache/t-9-commit-local-YYYYMMDDTHHMMZ.json` : repo, branche, HEAD avant, HEAD après, message de commit, fichiers committés, hash de sauvegarde avant écriture. Ou "non versionné — pas de commit, justification".

---

### T-10 — Écrire le pointeur snapshot dans le registre qui fait foi

**Objectif** : Déclarer le pointeur snapshot dans `snapshot-pointer.yaml` (registre qui fait foi pour les snapshots durables Kilo). Pointeur déclaré et vérifiable, pas de copie concurrente.

**Contenu du pointeur** : snapshot_id C718E3E8, hash SHA-256, constellation hash, chemin snapshot, chemin constellation, chemin manifeste, repo, strate, commit, branche, créé UTC, source, résolution_mode, validation, écarts vs C718E3E8.
**Sortie** : mise à jour de `.kilo/cache/snapshot-pointer.yaml` + preuve de lecture du pointeur (hash du fichier mis à jour).

---

## Phase B — Constellation, données prêtes pour les espaces (tâches 11-20)

### T-11 — Recompter exactement épics, roadmaps, tâches des 7 pilotes plus WAZAA

**Objectif** : Recompter sans `~`, épics, roadmaps et tâches des 7 pilotes (SKILLS, GOVERNANCE-HUB, DAX, TOPOS, NEXUS, REPO-STANDARDS, unified-design) plus WAZAA, par glob documenté et hash de chaque fichier compté.

**Méthode** : glob `**/EPICS/**/*.md`, `**/ROADMAPS/**/*.md`, `**/TASKS/**/*.md` (ou pattern adapté par repo), hash SHA-256 de chaque fichier.
**Sortie** : `.kilo/cache/t-11-recompte-pilotes-YYYYMMDDTHHMMZ.json` : par pilote, liste des fichiers avec chemin + hash + taille, totaux exacts (épics, roadmaps, tâches), total général.
**Référence** : constellation-counts (201 épics / 48 roadmaps / 36 tâches) à confirmer ou infirmer.

---

### T-12 — Résoudre le doublon EPIC-SKILLS-AGENTIC-004

**Objectif** : Deux fichiers lus, contenu comparé, renommage réversible de l'ID en double selon la convention, références mises à jour, test négatif sur l'ancien doublon.

**Méthode** :
1. Lire les deux fichiers portant l'ID `EPIC-SKILLS-AGENTIC-004`.
2. Comparer contenu (hash SHA-256).
3. Renommer l'ID en double (suffixe réversible, ex: `-004-bis` → traçable dans un fichier de correspondance).
4. Mettre à jour les références pointant vers l'ancien ID.
5. Test négatif : l'ancien ID ne doit plus résoudre (ou résoudre vers le nouveau via la table de correspondance).
**Sortie** : `.kilo/cache/t-12-doublon-EPIC-SKILLS-AGENTIC-004-YYYYMMDDTHHMMZ.json` : fichiers lus, hash contenu, décision de renommage, références mises à jour, résultat test négatif.

---

### T-13 — Confirmer ou réfuter RM-04 à RM-07 par source primaire DAX

**Objectif** : Pour chaque roadmap RM-04, RM-05, RM-06, RM-07, confirmer l'existence par source primaire DAX (fichier sur disque + entrée DB), pas par ordre de tableau.

**Sortie** : `.kilo/cache/t-13-rm-04-a-07-YYYYMMDDTHHMMZ.json` : par RM, statut (confirmé/réfuté), chemin source primaire, hash, contenu pertinent.

---

### T-14 — RM-08 à RM-10 : prouver absence ou existence par deux routes

**Objectif** : Pour RM-08, RM-09, RM-10, prouver l'absence ou l'existence par deux routes indépendantes.

**Routes** : Route 1 = recherche nom exact dans DAX (fichiers + DB). Route 2 = recherche par glob/pattern dans les 9 racines. Introuvable ≠ inexistant tant que les deux routes n'ont pas été parcourues.
**Sortie** : `.kilo/cache/t-14-rm-08-a-10-YYYYMMDDTHHMMZ.json` : par RM, route1 (trouvé/non trouvé + preuve), route2 (trouvé/non trouvé + preuve), conclusion (existe/absent/introuvable).

---

### T-15 — Pour DAX et NEXUS sans couche epic/roadmap/task : créer la couche minimale

**Objectif** : DAX et NEXUS n'ont pas de couche epic/roadmap/task. Créer la couche minimale conforme au format des autres pilotes, contenu issu des faits prouvés, statut `proposed`.

**Contenu** : fichier EPIC minimal, fichier ROADMAP minimal, fichier TASK minimal par pilote, format calqué sur GOVERNANCE-HUB/SKILLS, statut `proposed`, pas de promotion silencieuse.
**Sortie** : fichiers créés dans `D:\DO\WEB\TOOLS\L1-INFRA\DAX\EPICS/`, `ROADMAPS/`, `TASKS/` (et idem NEXUS) + hash de chaque fichier créé.

---

### T-16 — Construire le graphe corrélé meta → pôle → repo → epic → task → proof

**Objectif** : Pour les 7 pilotes, construire le graphe corrélé avec IDs stables, aucun ID orphelin, aucun lien pendant, validation automatique.

**Nœuds** : méta (niveau écologie), pôle (citizen/mémoire), repo (9 racines), epic, task, proof (commit/hash/chemin).
**Validation automatique** : chaque ID résolu, aucun lien en l'air, pas d'orphelin.
**Sortie** : `.kilo/cache/t-16-graph-corrige-YYYYMMDDTHHMMZ.json` : graphe (nodes + edges), rapport de validation (IDs orphelins = 0, liens pendants = 0).

---

### T-17 — Attacher à chaque nœud sa preuve

**Objectif** : Chaque nœud (meta, pôle, repo, epic, task) porte une preuve : commit, hash, chemin, statut (capture / proposition / vérifié ENV2 / committé ENV2 / publié ENV0 / figé). Pas de promotion silencieuse.

**Statuts autorisés** : `capture`, `proposition`, `verifie_ENV2`, `committe_ENV2`, `publie_ENV0`, `fige`.
**Sortie** : `.kilo/cache/t-17-preuves-nœuds-YYYYMMDDTHHMMZ.json` : pour chaque nœud, ID, type, preuve (commit/hash/chemin), statut, horodatage.

---

### T-18 — Générer les trois lentilles données

**Objectif** : Générer depuis le même snapshot hashé les trois lentilles : carte environnements, roadmap, gates et arbitrages. Triple horodatage honnête : relevé, snapshot, génération.

**Lentilles** :
1. Carte environnements (quelles racines dans quel environnement, quels profils).
2. Roadmap (épics/roadmaps/tâches par pilote, état).
3. Gates et arbitrages (gates préparés, décisions, écarts).
**Horodatage** : `releve_utc`, `snapshot_utc`, `generation_utc` (trois valeurs distinctes et honnêtes).
**Sortie** : `.kilo/cache/lentille-A-carte-environnements.json`, `lentille-B-roadmap.json`, `lentille-C-gates-arbitrages.json` (+ triple horodatage).

---

### T-19 — Contrôle croisé inter-lentilles automatisé

**Objectif** : Même ID, même valeur partout entre les trois lentilles. Tout écart corrigé à la source, jamais dans une lentille.

**Méthode** : script de comparaison automatique des IDs et valeurs entre lentille A, B, C. Rapport des écarts.
**Sortie** : `.kilo/cache/t-19-controle-croise-lentilles-YYYYMMDDTHHMMZ.json` : écarts trouvés (ID, valeur A, valeur B, valeur C, décision : corrigé à la source / écart nommé), corrigé = oui/non.

---

### T-20 — Test d'orientation automatisé

**Objectif** : Test d'orientation avec réponses sourcées par ID, chronomètre machine. Ne pas présenter l'auto-validation comme preuve d'orientation humaine.

**Méthode** : questionnaire automatisé (quel epic pour telle tâche, quelle preuve pour tel nœud, etc.), réponses sourcées par ID (commit/hash/chemin), temps machine mesuré.
**Sortie** : `.kilo/cache/t-20-test-orientation-YYYYMMDDTHHMMZ.json` : questions, réponses sourcées, chronomètre machine, résultat, mention explicite "auto-validation ≠ preuve d'orientation humaine".

---

### T-21 — Livrer le paquet données constellation durable et hashé

**Objectif** : Paquet constellation durable et hashé, prêt pour régénération des espaces Muse, avec liste des valeurs changées depuis le snapshot `540877f0…`.

**Contenu** : snapshot C718E3E8, constellation, trois lentilles, graphe corrélé, preuves, compteurs, triple horodatage, hash global du paquet.
**Liste des valeurs changées** : diff contre snapshot `540877f0…` (snapshot précédent).
**Sortie** : `.kilo/cache/paquet-constellation-durable-YYYYMMDDTHHMMZ.json` (ou archive hashée) + `.kilo/cache/t-21-valeurs-changees-depuis-540877f0-YYYYMMDDTHHMMZ.json`.

---

## Phase C — DAX, définitions et preuves (tâches 21-30)

### T-21 — Copie de travail de la DB DAX, mode lecture pour l'analyse

**Objectif** : Copie de travail de la DB DAX, mode lecture pour l'analyse. Hash de l'original avant et après ; l'original n'est jamais modifié dans ce plan.

**Fichier original** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db`.
**Copie** : `D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db.copy-travail-YYYYMMDDTHHMMZ` (ou sous `.kilo/cache/`).
**Hash** : SHA-256 de l'original avant copie, hash de la copie, hash de l'original après (doit être identique à l'avant).
**Sortie** : `.kilo/cache/t-21-copie-dax-lecture-YYYYMMDDTHHMMZ.json` : hash original avant, hash copie, hash original après, chemin copie, mode lecture confirmé.

---

### T-22 — Définition exacte des deux tables en conflit

**Objectif** : Définir exactement les deux tables en conflit (16 entités GOVERNANCE-HUB contre 0 dans `dax_entities_unified`) depuis le schéma et le code, pas depuis les rapports.

**Méthode** : lire le schéma SQL (`dax_sot_schema.sql` ou équivalent), lire le code qui crée/remplit les tables, identifier les deux tables, leurs colonnes, leurs contraintes.
**Sortie** : `.kilo/cache/t-22-definition-deux-tables-YYYYMMDDTHHMMZ.json` : nom des deux tables, schéma complet (colonnes, types, contraintes), origine dans le code (fichier + ligne), écart identifié.

---

### T-23 — Recompter proofs, git_proofs, roadmaps, entités par pilote sur la copie

**Objectif** : Recompter sur la copie de travail : proofs, git_proofs, roadmaps, entités par pilote. Comparer aux chiffres 3675, 2308, 8 et expliquer chaque écart.

**Sortie** : `.kilo/cache/t-23-recompte-dax-copie-YYYYMMDDTHHMMZ.json` : proofs (compte), git_proofs (compte), roadmaps (compte), entités par pilote (SKILLS, GOVERNANCE-HUB, DAX, TOPOS, NEXUS, REPO-STANDARDS, unified-design, et autres), comparaison vs 3675/2308/8, explication de chaque écart.

---

### T-24 — Quantifier REPLACE_TS dans git_proofs

**Objectif** : Quantifier REPLACE_TS dans `git_proofs` : lignes touchées, origine dans le code, correctif préparé et testé sur copie.

**Sortie** : `.kilo/cache/t-24-replace-ts-git-proofs-YYYYMMDDTHHMMZ.json` : nombre de lignes touchées, origine (fichier code + ligne), correctif préparé (description + fichier), résultat test sur copie (pass/fail).

---

### T-25 — Quantifier les 10 proofs à hash vide

**Objectif** : Quantifier les 10 proofs à hash vide : recalcul possible ou non, cause, correctif préparé sur copie.

**Sortie** : `.kilo/cache/t-25-proofs-hash-vide-YYYYMMDDTHHMMZ.json` : liste des 10 proofs (ID, cause hash vide, recalcul possible oui/non, correctif préparé), résultat test sur copie.

---

### T-26 — Préparer le remplissage de dax_entities_unified

**Objectif** : Préparer le remplissage de `dax_entities_unified` pour les pilotes à 0 entité, depuis les sources primaires, testé sur copie, chiffres avant/après.

**Pilotes à 0** : GOVERNANCE-HUB, DAX, TOPOS, NEXUS, REPO-STANDARDS, unified-design (selon snapshot C718E3E8).
**Sortie** : `.kilo/cache/t-26-remplissage-dax-entities-YYYYMMDDTHHMMZ.json` : pilote, entités avant (0), entités après (prévu), source primaire, test sur copie (pass/fail).

---

### T-27 — Tester la migration complète sur copie

**Objectif** : Tester la migration complète sur copie : intégrité, clés, compteurs, rollback démontré par restauration de la sauvegarde hashée.

**Méthode** : appliquer la migration sur la copie, vérifier intégrité (PRAGMA integrity_check), clés étrangères, compteurs, puis restaurer depuis la sauvegarde hashée et prouver le rollback.
**Sortie** : `.kilo/cache/t-27-migration-complete-copie-YYYYMMDDTHHMMZ.json` : intégrité avant/après, clés OK, compteurs avant/après, rollback démontré (oui/non), hash sauvegarde restaurée.

---

### T-28 — Chercher les preuves placeholder et dates littérales dans toute la DB

**Objectif** : Chercher les preuves placeholder et dates littérales dans toute la DB, pas seulement les pilotes ; liste exhaustive hashée.

**Méthode** : requêtes SQL sur toutes les tables pour détecter valeurs placeholder (ex: "TODO", "PLACEHOLDER", "XXXX", dates littérales comme "0001-01-01", "1970-01-01").
**Sortie** : `.kilo/cache/t-28-placeholder-dates-litterales-YYYYMMDDTHHMMZ.json` : liste exhaustive (table, colonne, ligne, valeur, hash de la ligne), total.

---

### T-29 — Documenter le schéma réel de DAX

**Objectif** : Documenter le schéma réel de DAX tel que lu, écarts avec la documentation existante, correction documentaire réversible committée localement.

**Sortie** : `.kilo/cache/t-29-schema-reel-dax-YYYYMMDDTHHMMZ.json` : schéma réel (tables, colonnes, types), écarts vs documentation existante, proposition de correction documentaire, hash du document corrigé, commit local si versionné.

---

### T-30 — Gate schéma préparé en une ligne

**Objectif** : Gate schéma préparé en une ligne au rapport final : migration testée sur copie, sauvegarde, rollback, chiffres ; application à la DB réelle non exécutée.

**Ligne unique** : `GATE-DAX-SCHEMA : migration testée sur copie (intégrité OK, clés OK, rollback démontré par restauration sauvegarde hashée), chiffres avant/après consignés ; application à la DB réelle NON exécutée dans ce plan.`

---

## Phase D — SKILLS, CITIZENS, VEX, PRIMUS (tâches 31-40)

### T-31 — Recompter SKILL.md sur disque canonique L4-TOOLS par deux méthodes indépendantes

**Objectif** : Recompter `SKILL.md` sur disque canonique `L4-TOOLS\SKILLS` par deux méthodes indépendantes ; expliquer tout écart avec 665.

**Méthode A** : `git ls-files` + `SKILL.md` (tracked). Méthode B : `Get-ChildItem -Recurse -Filter SKILL.md` (disque).
**Sortie** : `.kilo/cache/t-31-recompte-skill-md-YYYYMMDDTHHMMZ.json` : compteur méthode A, compteur méthode B, écart avec 665, explication.

---

### T-32 — Valider REGISTRY SKILLS

**Objectif** : Valider REGISTRY SKILLS : schéma, IDs uniques, chemins existants, header et metadata concordants ; test négatif sur entrée cassée en copie.

**Sortie** : `.kilo/cache/t-32-validation-registry-YYYYMMDDTHHMMZ.json` : schéma OK/KO, IDs uniques OK/KO, chemins existants OK/KO (liste des manquants), header/metadata concordants OK/KO, test négatif entrée cassée (pass/fail).

---

### T-33 — CITIZENS fait foi : écrire dans VEX le pointeur secondaire vers CITIZENS

**Objectif** : CITIZENS fait foi (arbitrage Geri). Écrire dans VEX le pointeur secondaire vers CITIZENS, aucune suppression VEX, sauvegarde hashée avant.

**Sauvegarde** : hash de `vex.yaml` (et fichiers VEX concernés) avant écriture.
**Sortie** : `.kilo/cache/t-33-pointeur-vex-vers-citoyens-YYYYMMDDTHHMMZ.json` : fichiers VEX modifiés, pointeur secondaire ajouté, aucune suppression VEX (vérifié), hash sauvegarde avant, hash après.

---

### T-34 — Recompter VEX et lister les écarts VEX contre CITIZENS 261

**Objectif** : Recompter VEX et lister les écarts VEX contre CITIZENS 261, classés : doublon, absent, divergent ; aucune fusion silencieuse.

**Sortie** : `.kilo/cache/t-34-ecarts-vex-contre-citoyens-YYYYMMDDTHHMMZ.json` : total VEX, écarts classés (doublon / absent / divergent) avec détail par entrée, aucune fusion silencieuse (mention explicite).

---

### T-35 — Les 61 orphelins CITIZENS : vérifier chacun

**Objectif** : Les 61 orphelins CITIZENS : vérifier chacun, statut et chemin ; corriger les pointeurs cassés de façon réversible.

**Sortie** : `.kilo/cache/t-35-orphelins-citoyens-61-YYYYMMDDTHHMMZ.json` : par orphelin (id, statut, chemin, existant oui/non, pointeur corrigé oui/non, réversible oui/non), sauvegarde hashée avant correction.

---

### T-36 — PRIMUS : les 9 primitives déclarées sans fichier .py

**Objectif** : Les 9 primitives déclarées sans fichier `.py`, chercher par deux routes, puis créer les squelettes conformes au format existant ou marquer l'écart prouvé ; aucune sémantique inventée.

**Routes** : Route 1 = recherche nom exact dans PRIMUS. Route 2 = recherche par glob dans L4-TOOLS/PRIMUS et L2-PLATFORM.
**Sortie** : `.kilo/cache/t-36-primus-primitives-sans-py-YYYYMMDDTHHMMZ.json` : par primitive, route1, route2, squelette créé (oui/non + chemin) ou écart prouvé (introuvable après deux routes), aucune sémantique inventée.

---

### T-37 — Les 33 primitives sans consommateur : graphe primitive → consommateur

**Objectif** : Les 33 primitives sans consommateur : graphe primitive → consommateur recalculé, consommateurs réels cherchés dans les repos, écarts nommés.

**Sortie** : `.kilo/cache/t-37-primitives-sans-consommateur-YYYYMMDDTHHMMZ.json` : graphe (primitive → consommateurs réels trouvés), écarts nommés (primitive sans consommateur trouvé), pas d'invention.

---

### T-38 — Relations skill → citoyen

**Objectif** : Établir les relations prouvées par référence explicite, zéro relation inventée ; le 0 actuel est réfuté ou confirmé par la méthode.

**Méthode** : chercher des références explicites (import, require, appel, config) liant un skill à un citoyen dans le code. Aucune relation déduite sans preuve textuelle.
**Sortie** : `.kilo/cache/t-38-relations-skill-citoyen-YYYYMMDDTHHMMZ.json` : liste des relations prouvées (skill, citoyen, preuve textuelle, fichier, ligne), mention "0 actuel réfuté" ou "0 actuel confirmé".

---

### T-39 — Compteurs CITIZENS divergents historiques (47/98/108/188/195/261)

**Objectif** : Tracer chaque compteur à sa source datée, corriger les documents qui annoncent un chiffre faux, commit local.

**Sortie** : `.kilo/cache/t-39-compteurs-citoyens-historiques-YYYYMMDDTHHMMZ.json` : par compteur (47, 98, 108, 188, 195, 261), source datée (fichier, date, contexte), verdict (justifié / faux à corriger), correction appliquée (oui/non), commit local.

---

### T-40 — Rapport de cohérence registres

**Objectif** : Un compteur par registre, une source, une date ; tout document contradictoire restant est listé.

**Sortie** : `.kilo/cache/t-40-rapport-coherence-registres-YYYYMMDDTHHMMZ.json` : par registre (SKILLS REGISTRY, SKILLS MANIFEST, CITIZENS.yaml, VEX, SOT, TOPOS, NEXUS, REPO-STANDARDS, DAX), compteur, source, date, contradictions résiduelles listées.

---

## Phase E — Clone SKILLS et triages préparés (tâches 41-50)

### T-41 — Clone hors strate D:\DO\WEB\TOOLS\SKILLS : recomptage exact

**Objectif** : Recomptage exact des `SKILL.md` du clone hors strate, HEAD, branche, status ; trancher le 772 contre 464 par la méthode, pas par le rapport.

**Sortie** : `.kilo/cache/t-41-clone-hors-strate-recompte-YYYYMMDDTHHMMZ.json` : chemin clone, compteur SKILL.md (méthode A + méthode B), HEAD, branche, status, verdict 772 vs 464 (lequel est correct selon la méthode).

---

### T-42 — Diff de contenu clone contre canonique

**Objectif** : Diff de contenu clone contre canonique : fichiers uniques au clone, uniques au canonique, divergents ; hash par fichier.

**Sortie** : `.kilo/cache/t-42-diff-clone-canonique-YYYYMMDDTHHMMZ.json` : fichiers uniques clone (chemin + hash), fichiers uniques canonique (chemin + hash), fichiers divergents (chemin + hash clone + hash canonique).

---

### T-43 — Contenu unique du clone : rapatrier en copie réversible

**Objectif** : Le contenu unique du clone : le rapatrier en copie réversible dans une zone de tri datée du canonique, manifeste hashé, rien supprimé.

**Zone de tri** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\cache\triage-clone-YYYYMMDDTHHMMZ/`.
**Sortie** : `.kilo/cache/t-43-rapatriement-clone-unique-YYYYMMDDTHHMMZ.json` : fichiers rapatriés (chemin source clone, chemin destination tri, hash), manifeste hashé, aucune suppression exécutée.

---

### T-44 — Définir « clone illégitime » depuis les conventions de strates

**Objectif** : Définir « clone illégitime » depuis les conventions de strates existantes, proposition écrite statut `proposed` ; si la définition manque, écart nommé, pas d'invention.

**Sortie** : `.kilo/cache/t-44-definition-clone-illegitime-YYYYMMDDTHHMMZ.json` : définition proposée, conventions de strates invoquées, statut `proposed`, écart nommé si définition manquante.

---

### T-45 — D-10 GOVERNANCE-HUB : classer les 14 non suivis et les stashes et worktrees

**Objectif** : Classer les 14 non suivis et les stashes (8) et worktrees (3) de GOVERNANCE-HUB, chaque élément : garder, archiver en copie, candidat suppression préparé ; aucune suppression exécutée.

**Sortie** : `.kilo/cache/t-45-govhub-classement-YYYYMMDDTHHMMZ.json` : par élément (fichier non suivi / stash / worktree), décision (garder / archiver en copie / candidat suppression préparé), justification, aucune suppression exécutée (mention explicite).

---

### T-46 — Stashes GOVERNANCE-HUB : contenu de chacun lu et résumé

**Objectif** : Contenu de chaque stash lu et résumé, doublons prouvés par diff, restauration testée en worktree temporaire.

**Sortie** : `.kilo/cache/t-46-stashes-govhub-YYYYMMDDTHHMMZ.json` : par stash (id, contenu résumé, hash), doublons prouvés par diff (paire de stashes identiques), restauration testée en worktree temporaire (pass/fail).

---

### T-47 — DevTools : classer les 665 changements disque par famille

**Objectif** : Classer les 665 changements disque par famille, chiffres exacts par famille, échantillon hashé par famille.

**Sortie** : `.kilo/cache/t-47-devtools-classement-665-YYYYMMDDTHHMMZ.json` : par famille (ex: logs, cache, build, config, source, data), nombre exact, échantillon hashé (3 fichiers par famille avec hash), total 665.

---

### T-48 — DevTools divergence HEAD contre origin

**Objectif** : DevTools divergence HEAD contre origin : chaîne de commits lue, écart expliqué, réconciliation préparée en branche locale, aucun merge exécuté.

**Sortie** : `.kilo/cache/t-48-devtools-divergence-head-origin-YYYYMMDDTHHMMZ.json` : chaîne de commits (HEAD..origin/main), écart expliqué, branche locale de réconciliation créée (oui/non, nom), aucun merge exécuté (mention explicite).

---

### T-49 — Préparer les gates suppression et merge en lignes uniques

**Objectif** : Préparer les gates suppression et merge en lignes uniques au rapport final, avec sauvegarde hashée et rollback démontré pour chacun.

**Lignes uniques** :
- `GATE-SUPPRESSION-<cible> : sauvegarde hashée avant, rollback démontré par restauration, suppression non exécutée dans ce plan.`
- `GATE-MERGE-<branche> : sauvegarde hashée avant, rollback démontré, merge non exécuté dans ce plan.`
**Sortie** : `.kilo/cache/t-49-gates-suppression-merge-YYYYMMDDTHHMMZ.json` : liste des gates préparés (une ligne chacun), sauvegarde hashée, rollback démontré.

---

### T-50 — Vérifier qu'aucune suppression, aucun merge, aucun push n'a eu lieu

**Objectif** : Vérifier qu'aucune suppression, aucun merge, aucun push n'a eu lieu dans les phases A à E : status et log à l'appui.

**Méthode** : `git status` et `git log` sur chaque repo touché, confirmer que HEAD n'a pas avancé par merge/push, qu'aucun fichier n'a été supprimé.
**Sortie** : `.kilo/cache/t-50-verification-aucune-destruction-YYYYMMDDTHHMMZ.json` : par repo, HEAD avant/après, status propre, suppression=0, merge=0, push=0.

---

## Phase F — Gouvernance et registres maîtres (tâches 51-60)

### T-51 — SOT GOVERNANCE-HUB : recomptage des 189 entrées

**Objectif** : Recomptage des 189 entrées, strates, actifs et dormants ; écarts avec les compteurs annoncés 152/189/209/220+ tracés à leur source.

**Sortie** : `.kilo/cache/t-51-sot-recompte-189-YYYYMMDDTHHMMZ.json` : total 189, par strate, actifs, dormants, écart vs 152/189/209/220+ avec source datée de chaque compteur annoncé.

---

### T-52 — Les 50 entrées SOT absentes de DAX

**Objectif** : Liste recalculée par nom exact, chaque entrée classée par les deux routes de recherche, introuvable distingué d'inexistant.

**Routes** : Route 1 = recherche dans DAX (DB + fichiers). Route 2 = recherche dans les 9 racines par nom.
**Sortie** : `.kilo/cache/t-52-sot-absents-dax-50-YYYYMMDDTHHMMZ.json` : par entrée (nom exact, route1, route2, statut trouvé/introuvable/inexistant), total 50.

---

### T-53 — depends_on et bridges du SOT

**Objectif** : Remplir `depends_on` et bridges du SOT depuis les références explicites prouvées, champ vide quand la preuve manque, jamais deviné.

**Sortie** : `.kilo/cache/t-53-depends-on-bridges-sot-YYYYMMDDTHHMMZ.json` : par entrée SOT, depends_on (liste ou vide), bridges (liste ou vide), preuve (fichier, ligne), jamais deviné.

---

### T-54 — Rôle générique outil_ecosysteme

**Objectif** : Reclasser les entrées dont le rôle réel est prouvé par leur repo, reste nommé comme écart.

**Sortie** : `.kilo/cache/t-54-role-outil-ecosysteme-YYYYMMDDTHHMMZ.json` : par entrée reclassée, ancien rôle, nouveau rôle prouvé, preuve (repo), écarts restants nommés.

---

### T-55 — TOPOS : réparer topology.yaml invalide en copie

**Objectif** : Réparer `topology.yaml` invalide en copie, validation YAML, diff minimal, commit local si tests verts ; registry 62 entrées et doublons traités pareil.

**Sortie** : `.kilo/cache/t-55-topos-topology-repare-YYYYMMDDTHHMMZ.json` : fichier original, copie, validation YAML OK/KO, diff minimal, commit local (oui/non + hash), registry 62 entrées, doublons traités (détail).

---

### T-56 — TOPOS pointeurs vers ADR-2026-12-17-003 et fiches environnements

**Objectif** : Présence textuelle vérifiée, pointeur déclaré cible, résolution, validation.

**Sortie** : `.kilo/cache/t-56-topos-pointeurs-adr-YYYYMMDDTHHMMZ.json` : pointeur vers ADR-2026-12-17-003 (présent oui/non, cible déclarée, résolu oui/non), pointeurs vers fiches environnements (idem).

---

### T-57 — NEXUS : inventorier les coquilles *_ir vides

**Objectif** : Inventorier les coquilles `*_ir` vides, contenu réel contre déclaré, couche minimale proposée sans sémantique inventée.

**Sortie** : `.kilo/cache/t-57-nexus-coquilles-ir-YYYYMMDDTHHMMZ.json` : par coquille `*_ir`, déclaré, contenu réel, écart, couche minimale proposée (statut `proposed`, pas de sémantique inventée).

---

### T-58 — REPO-STANDARDS : isoler le cœur RSS réel des 51 dossiers

**Objectif** : Isoler le cœur RSS réel des 51 dossiers, carte des consommateurs par copie contre par pointeur, écarts nommés.

**Sortie** : `.kilo/cache/t-58-repo-standards-coeur-rss-YYYYMMDDTHHMMZ.json` : cœur RSS isolé (liste dossiers/fichiers), carte consommateurs (par copie vs par pointeur), écarts nommés.

---

### T-59 — unified-design paradigme 9

**Objectif** : Statut `proposed` confirmé ou réfuté par source, aucun passage en figé sans arbitrage Geri.

**Sortie** : `.kilo/cache/t-59-unified-design-paradigme-9-YYYYMMDDTHHMMZ.json` : statut actuel, source consultée, confirmé `proposed` ou réfuté, pas de passage en figé.

---

### T-60 — ONTOLOGY et pôle neurosémantique

**Objectif** : Vérifier les 4 commits du hub sur disque et ENV0, statut `proposed` partout, pointeurs CTULU et gate DevTools rglob retestés.

**Sortie** : `.kilo/cache/t-60-ontology-pole-neurosemantique-YYYYMMDDTHHMMZ.json` : 4 commits (disque + ENV0, hash, correspondance), statut `proposed` par commit, pointeurs CTULU vérifiés, gate DevTools rglob retesté (résultat).

---

## Phase G — Pont Muse ↔ Kilo T0, diagnostic (tâches 61-70)

### T-61 — Reproduire localement la fenêtre T0 non répondante

**Objectif** : Serveur lancé en local seul, health, list_roots, read_file étalon, git_status ; exit codes et logs.

**Sortie** : `.kilo/cache/t-61-reproduction-fenetre-t0-YYYYMMDDTHHMMZ.json` : health (code/réponse), list_roots (code/réponse), read_file étalon (code/réponse), git_status (code/réponse), logs, exit codes.

---

### T-62 — Diagnostiquer la cause des trois échecs d'appel Muse

**Objectif** : Cause prouvée, pas supposée : processus, port 8796, PID périmé, serve config.

**Sortie** : `.kilo/cache/t-62-diagnostic-echecs-muse-YYYYMMDDTHHMMZ.json` : échec 1 (cause prouvée + preuve), échec 2 (cause prouvée + preuve), échec 3 (cause prouvée + preuve), pas de supposition non étayée.

---

### T-63 — Corriger la cause de façon réversible

**Objectif** : Sauvegarde hashée de config et server.py avant, server.py hash avant/après.

**Sortie** : `.kilo/cache/t-63-correction-cause-reversible-YYYYMMDDTHHMMZ.json` : fichier config hash avant, fichier server.py hash avant, correction appliquée, server.py hash après, réversible (oui/non + preuve de reversibilité).

---

### T-64 — Retester les refus

**Objectif** : .env, agent_keys.json, traversée hors racine, symlink et junction, taille excessive, binaire ; chaque refus avec son code.

**Sortie** : `.kilo/cache/t-64-retest-refus-YYYYMMDDTHHMMZ.json` : par refus (.env, agent_keys.json, traversée hors racine, symlink, junction, taille excessive, binaire), code de refus, résultat (refusé OK / autorisé KO).

---

### T-65 — Vérifier .git/index inchangé par git_status sur les 9 racines

**Objectif** : Hash avant/après sur les 9 racines, confirmer .git/index inchangé.

**Sortie** : `.kilo/cache/t-65-git-index-inchange-9-racines-YYYYMMDDTHHMMZ.json` : par racine, hash .git/index avant, hash .git/index après, inchangé (oui/non).

---

### T-66 — ACL du fichier token

**Objectif** : État actuel lu sans exposer la valeur, durcissement préparé ou appliqué si réversible sans privilège manquant ; écart SeSecurityPrivilege nommé si toujours bloquant.

**Sortie** : `.kilo/cache/t-66-acl-fichier-token-YYYYMMDDTHHMMZ.json` : état actuel (lecture sans valeur), durcissement préparé/appliqué (oui/non + détail), écart SeSecurityPrivilege (nommé si bloquant).

---

### T-67 — Audit log du pont

**Objectif** : Entrées, absence de token et de contenu de fichier, rotation vérifiée.

**Sortie** : `.kilo/cache/t-67-audit-log-pont-YYYYMMDDTHHMMZ.json` : entrées listées, absence de token (vérifié), absence de contenu de fichier (vérifié), rotation vérifiée (oui/non).

---

### T-68 — Procédure d'ouverture et fermeture de fenêtre écrite et testée en local

**Objectif** : Démarrage, health, fermeture, port fermé prouvé, aucun processus résident.

**Sortie** : `.kilo/cache/t-68-procedure-ouverture-fermeture-YYYYMMDDTHHMMZ.json` : procédure écrite, test local (démarrage OK, health OK, fermeture OK, port fermé prouvé, aucun processus résident OK).

---

### T-69 — Gate exposition préparé en une ligne

**Objectif** : Fenêtre tailnet prête à ouvrir sur GO final de Geri, durée et fermeture incluses ; aucune exposition dans ce plan.

**Ligne unique** : `GATE-EXPOSITION-T0 : fenêtre tailnet prête à ouvrir sur GO final de Geri, durée < X, fermeture incluse ; aucune exposition exécutée dans ce plan.`
**Sortie** : `.kilo/cache/t-69-gate-exposition-YYYYMMDDTHHMMZ.json` : la ligne du gate, durée prévue, fermeture prévue, aucune exposition exécutée.

---

### T-70 — Mettre à jour le README du pont

**Objectif** : Diagnostic, correctif et procédure ; commit local si versionné.

**Sortie** : `.kilo/cache/t-70-readme-pont-maj-YYYYMMDDTHHMMZ.json` : fichier README modifié, contenu (diagnostic, correctif, procédure), commit local (oui/non + hash).

---

## Phase H — IDs, épics et preuves fines (tâches 71-80)

### T-71 — Inventaire des IDs RM, EPIC, TASK des 7 pilotes

**Objectif** : Unicité, format, collisions, orphelins ; liste exhaustive hashée.

**Sortie** : `.kilo/cache/t-71-inventaire-ids-YYYYMMDDTHHMMZ.json` : par ID (type RM/EPIC/TASK, valeur, pilote, chemin, hash), collisions détectées, orphelins détectés, liste exhaustive hashée.

---

### T-72 — Chaque épic sans tâche et chaque tâche sans épic

**Objectif** : Classés, couche manquante créée en `proposed` quand le format le permet.

**Sortie** : `.kilo/cache/t-72-epic-sans-tache-tache-sans-epic-YYYYMMDDTHHMMZ.json` : par épic sans tâche (ID, classification), par tâche sans épic (ID, classification), couche manquante créée (oui/non + chemin + statut proposed).

---

### T-73 — GOVERNANCE-HUB et REPO-STANDARDS : compteurs exacts au fichier près

**Objectif** : Fin des `~71` et `~75`.

**Sortie** : `.kilo/cache/t-73-compteurs-govhub-repestandards-YYYYMMDDTHHMMZ.json` : GOVERNANCE-HUB (compteur exact par type de fichier), REPO-STANDARDS (compteur exact par type de fichier), fin des approximations `~71` / `~75`.

---

### T-74 — WAZAA bonus : compteurs exacts

**Objectif** : Compteurs exacts, zones sensibles toujours refusées par le pont, citizens et topics recomptés.

**Sortie** : `.kilo/cache/t-74-wazaa-bonus-YYYYMMDDTHHMMZ.json` : compteurs exacts (fichiers, citizens, topics), zones sensibles refusées par pont (liste), citizens recomptés, topics recomptés.

---

### T-75 — Preuves attachées aux épics

**Objectif** : Commit ou hash vérifiable, sinon statut `attested` ou `described`, jamais `proven` sans artefact.

**Sortie** : `.kilo/cache/t-75-preuves-epics-YYYYMMDDTHHMMZ.json` : par épic, preuve (commit/hash vérifiable oui/non), sinon statut `attested` ou `described`, jamais `proven` sans artefact (mention explicite).

---

### T-76 — Chaîne de supersession des rapports

**Objectif** : Chaque chiffre supersédé de la nuit relié à son remplaçant daté, pour qu'aucun ancien chiffre ne resserve.

**Sortie** : `.kilo/cache/t-76-chaine-supersession-YYYYMMDDTHHMMZ.json` : par chiffre supersédé (valeur ancienne, date, valeur remplaçante, date, lien de supersession), aucun ancien chiffre sans remplaçant.

---

### T-77 — Cache causal : état des phases A à C relu

**Objectif** : REF-089/090 sans LCLOCK/VERSION classés selon la définition figée, golden recalculé, correction préparée et testée en copie.

**Sortie** : `.kilo/cache/t-77-cache-causal-ref-089-090-YYYYMMDDTHHMMZ.json` : état phases A à C relu, REF-089 (classement selon définition figée), REF-090 (id), golden recalculé (oui/non + hash), correction préparée et testée en copie (pass/fail).

---

### T-78 — Relations du cache et citants de REF-042 recomptés

**Objectif** : L'écart 58 vers 62 et 18 vers 19 expliqué ou nommé défaut.

**Sortie** : `.kilo/cache/t-78-relations-cache-ref-042-YYYYMMDDTHHMMZ.json` : relations du cache (compte avant/après), citants de REF-042 (compte avant/après), écart 58→62 expliqué ou nommé défaut, écart 18→19 expliqué ou nommé défaut.

---

### T-79 — .causal : validation bijectivité et acyclicité retestée

**Objectif** : Sur le corpus disponible, paramètre: et outil: selon la définition figée du 2026-12-16.

**Sortie** : `.kilo/cache/t-79-causal-bijectivite-acyclicite-YYYYMMDDTHHMMZ.json` : bijectivité (OK/KO + preuve), acyclicité (OK/KO + preuve), paramètre: et outil: selon définition figée 2026-12-16, corpus disponible listé.

---

### T-80 — KG-CAUSAL : écart disque contre ENV0 relu

**Objectif** : Commit local de2da0f et bloc Suite C préservés tels quels, gate push préparé en une ligne.

**Ligne unique** : `GATE-KG-CAUSAL-PUSH : commit de2da0f préservé, bloc Suite C intact, push non exécuté dans ce plan.`
**Sortie** : `.kilo/cache/t-80-kg-causal-ecarts-YYYYMMDDTHHMMZ.json` : écart disque vs ENV0 relu, commit de2da0f (préservé oui/non), bloc Suite C (préservé oui/non), gate push en ligne unique.

---

## Phase I — Vérification croisée et autopoïèse (tâches 81-90)

### T-81 — Relecture indépendante du travail du plan

**Objectif** : Seconde passe outillée : chaque affirmation du futur rapport reliée à son artefact.

**Sortie** : `.kilo/cache/t-81-relecture-independante-YYYYMMDDTHHMMZ.json` : par affirmation du rapport, artefact relié (chemin + hash), vérifiée (oui/non).

---

### T-82 — Audit des incohérences rapport contre diff contre tests contre état Git

**Objectif** : Toute incohérence corrigée ou nommée.

**Sortie** : `.kilo/cache/t-82-audit-incoherences-YYYYMMDDTHHMMZ.json` : par incohérence (rapport vs diff vs tests vs Git), décision (corrigée / nommée), preuve.

---

### T-83 — Commits locaux atomiques par repo et sujet

**Objectif** : Messages nommant chiffres et preuves ; liste des commits avec HEAD avant/après.

**Sortie** : `.kilo/cache/t-83-commits-locaux-YYYYMMDDTHHMMZ.json` : par commit (repo, sujet, message, HEAD avant, HEAD après, fichiers, preuve).

---

### T-84 — Vérification finale des 9 racines

**Objectif** : HEAD, status, aucun changement préexistant perdu, sauvegarde hashée de tout fichier touché retrouvable.

**Sortie** : `.kilo/cache/t-84-verification-finale-9-racines-YYYYMMDDTHHMMZ.json` : par racine, HEAD, status, aucun changement préexistant perdu (oui/non), sauvegarde hashée de chaque fichier touché (chemin + hash + retrouvable oui/non).

---

### T-85 — Snapshot final régénéré après écritures

**Objectif** : Deux passes identiques, diff contre le snapshot de la tâche 7 expliqué ligne à ligne.

**Sortie** : `.kilo/cache/t-85-snapshot-final-regene-YYYYMMDDTHHMMZ.json` : pass1_hash, pass2_hash, identiques (oui/non), diff vs snapshot T-7 expliqué ligne à ligne.

---

### T-86 — Paquet constellation final régénéré sur le snapshot final

**Objectif** : Contrôles inter-lentilles verts ou écarts nommés.

**Sortie** : `.kilo/cache/t-86-paquet-constellation-final-YYYYMMDDTHHMMZ.json` : paquet régénéré, hash, contrôles inter-lentilles (verts / écarts nommés avec détail).

---

### T-87 — Liste des gates préparés, une ligne chacun

**Objectif** : Push par repo, suppressions, merges, schéma DAX, exposition T0 ; chacun avec sauvegarde et rollback.

**Sortie** : `.kilo/cache/t-87-liste-gates-prepares-YYYYMMDDTHHMMZ.json` : par gate (une ligne : type, cible, sauvegarde hashée, rollback démontré, non exécuté dans ce plan).

---

### T-88 — Décisions prises seul pendant le plan

**Objectif** : Liste complète, convention invoquée, alternative écartée, coût de retour en arrière.

**Sortie** : `.kilo/cache/t-88-decisions-prises-seules-YYYYMMDDTHHMMZ.json` : par décision (contexte, décision, convention invoquée, alternative écartée, coût de retour en arrière).

---

### T-89 — Générer le plan suivant, 120 tâches

**Objectif** : Depuis les écarts prouvés de ce plan, même politique d'autonomie en tête, aucun GO intermédiaire prévu.

**Sortie** : fichier plan 120 tâches (sous `.kilo/plans/`), nommé selon la convention `1797xxxxxxxxxxx-plan-kilo-120-taches-<sujet>.md`, politique d'autonomie en tête.

---

### T-90 — Rapport unique final

**Objectif** : Tâches faites, preuves hash et commits, écarts, décisions prises seul, gates préparés en lignes uniques, plan 120 tâches joint. Puis silence jusqu'à l'arbitrage de Geri.

**Sortie** : `.kilo/cache/rapport-final-kilo-90-taches-YYYYMMDDTHHMMZ.md` contenant :
- Tâches faites (1-90 avec statut et preuve)
- Preuves (hash SHA-256, commits, exit codes, tests positifs/négatifs)
- Écars (nommés, datés, avec décision)
- Décisions prises seul (liste complète)
- Gates préparés (lignes uniques)
- Plan 120 tâches joint (référence au fichier)
- Mention "silence jusqu'à l'arbitrage de Geri"

---

## Gates préparés (lignes uniques pour le rapport final)

| # | Gate | Ligne unique |
|---|------|-------------|
| G1 | Push par repo | `GATE-PUSH-<repo> : sauvegarde hashée avant, rollback démontré, push non exécuté dans ce plan.` |
| G2 | Suppressions | `GATE-SUPPRESSION-<cible> : sauvegarde hashée avant, rollback démontré par restauration, suppression non exécutée dans ce plan.` |
| G3 | Merges | `GATE-MERGE-<branche> : sauvegarde hashée avant, rollback démontré, merge non exécuté dans ce plan.` |
| G4 | Schéma DAX | `GATE-DAX-SCHEMA : migration testée sur copie (intégrité OK, clés OK, rollback démontré par restauration sauvegarde hashée), chiffres avant/après consignés ; application à la DB réelle NON exécutée dans ce plan.` |
| G5 | Exposition T0 | `GATE-EXPOSITION-T0 : fenêtre tailnet prête à ouvrir sur GO final de Geri, durée et fermeture incluses ; aucune exposition exécutée dans ce plan.` |
| G6 | KG-CAUSAL push | `GATE-KG-CAUSAL-PUSH : commit de2da0f préservé, bloc Suite C intact, push non exécuté dans ce plan.` |

---

## Décisions prises seul pendant le plan (exemples, à compléter à l'exécution)

| Décision | Convention invoquée | Alternative écartée | Coût de retour en arrière |
|----------|-------------------|---------------------|--------------------------|
| Emplacement snapshot/constellation : `.kilo/cache/` (SKILLS, L4-TOOLS) | Convention en vigueur (snapshot-pointer.yaml déjà en place) | Copie dans un répertoire dédié hors `.kilo` | Faible (déplacer les fichiers + mettre à jour le pointeur) |
| Pas de commit si repo non versionné | Règle "aucun push", commit local uniquement si versionné | Forcer un commit hors git | Nul |
| Aucun merge/suppression/push dans ce plan | Politique d'autonomie (gates irréversibles préparés uniquement) | Exécuter les merges/suppressions | Moyen (git reset/reflog pour annuler) |
| Couche minimale DAX/NEXUS en `proposed` | Format des autres pilotes, statut `proposed` | Passer en `figé` sans arbitrage Geri | Faible (changement de statut YAML) |

---

## Livrables attendus à la fin du plan

Tous dans `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\cache/` (sauf le plan 120 tâches dans `.kilo/plans/` et le rapport final) :
- Fichiers JSON de preuve par tâche (T-1 à T-90)
- Snapshot C718E3E8, constellation, manifeste, pointeur (déjà présents, vérifiés)
- Snapshot régénéré (2 passes identiques)
- Trois lentilles (A, B, C) + contrôle croisé
- Paquet constellation durable hashé
- Rapport final unique (`.kilo/cache/rapport-final-kilo-90-taches-*.md`)
- Plan 120 tâches (`.kilo/plans/1797xxxxxxxxxxx-*.md`)

---

## Fin de plan

Ce plan est prêt pour implémentation par un agent exécutant. Aucun push, aucun merge, aucune suppression, aucun changement de schéma DB réelle, aucune exposition T0 ne doit être exécuté dans ce plan.