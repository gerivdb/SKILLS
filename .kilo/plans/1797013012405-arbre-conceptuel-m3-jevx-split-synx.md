# Plan — Arbre conceptuel M3 JEVX/SPLIT/SYNX : prévention des erreurs d'architecture et de procédure

## Objectif

Institutionnaliser les artefacts M3 (M3 BRANCHE, M3 TREE, M3 SYNAPSE, M3 DRIVER) et le modèle triple JEVX/SPLIT/SYNX pour prévenir toute reproduction de l'erreur observée sur `skills/consolidate-perp-to-perplexity` : branche obsolète ramenée vers l'avant du graphe, 571 commits derrière `main`, aucun commit cherry-pickable, fusion régressive impossible, perte de temps et de tokens.

## Constat de l'incident

- `skills/consolidate-perp-to-perplexity` : ancêtre commun `0570fc4`, retard de 571 commits sur `main`.
- `main` contient déjà `perfection/` avec 199 fichiers contre 76 dans la branche → fusion régressive.
- `git log branche --not main` : aucun commit unique cherry-pickable.
- Branches locales non mergeées : 32 (liste complète ci-dessous).
- Branche courante `skills/migrate-2026-05-26` : modifications non commitées (`.kilo/plans/CLAWX-Validator/*`, `interception-log.txt`).
- Décision : abandon/fermeture de `skills/consolidate-perp-to-perplexity`, aucun cherry-pick.

## Modèle triple JEVX / SPLIT / SYNX

| Élément | Rôle | Couche logique | Entrée | Sortie |
|---------|------|----------------|--------|--------|
| **JEVX** | Jonction / Évaluation / Décision | N+1 | Branches candidates | Merge / Abandon / Rework |
| **SPLIT** | Fragmentation / Travail parallèle | N+2 | Main + objectif de feature | Branche avec commits uniques |
| **SYNX** | Synchronisation / Fusion / Convergence | N+3 | Branche approuvée par JEVX | Main mis à jour, branche supprimée |

### États de branche

- **État A — Fragmenté (SPLIT)** : branche isolée, en développement.
- **État B — En évaluation (JEVX)** : branche soumise à revue, gate de mergeabilité.
- **État C — Synchronisé (SYNX)** : branche mergeée dans `main`, supprimée localement.

### Transitions

- SPLIT → JEVX : soumission pour revue (`pr-lifecycle-gate` ETAPE-1).
- JEVX → SYNX : merge approuvé + suppression branche (`pr-lifecycle-gate` ETAPE-3/5).
- JEVX → SPLIT : rejet, rework demandé.
- JEVX → ABANDON : branche obsolète (ex: `consolidate-perp-to-perplexity`).
- SPLIT → ABANDON : branche orpheline sans valeur.

## Invariants architecturaux (ARCH)

- **ARCH-1** : Hiérarchie des couches logiques (N+1→N+4). Aucune opération N+3 sans validation N+1 (SOT) et N+4 (audit) préalables.
- **ARCH-2** : Invariant de l'ancrage sur `main`. Toute branche feature doit être créée depuis `main` à jour (BOOT-1/BOOT-4).
- **ARCH-3** : Invariant de non-régression du contenu. Fusion interdite si le dossier cible sur la branche a moins de fichiers que sur `main`.
- **ARCH-4** : Invariant de contenu unique (cherry-pick guard). `git log branche --not main` doit retourner des commits avant tout rapprochement.
- **ARCH-5** : Invariant de propreté avant checkout/fusion. Stash obligatoire des modifications non commitées.

## Invariants écosystémiques (ECOSY)

- **ECOSY-1** : Swarm-Lease exclusif par repo (SL1-SL5). Un seul bail actif à la fois par {repo × périmètre}.
- **ECOSY-2** : Session Boot Sequence complète (BOOT-0 → BOOT-7). Aucun gate sauté.
- **ECOSY-3** : Registre tripartite cohérent (`known_repositories.yaml` ↔ `TOPOS/registry/repos.json` ↔ `local_path`).
- **ECOSY-4** : Preuve matérielle obligatoire (DAO-001 / GEN-012 DESIGN-E). Toute déclaration de statut requiert preuve brute : code de sortie, hash SHA-256, timestamp UTC.
- **ECOSY-5** : Cycle de vie des branches (`pr-lifecycle-gate`). Création → Revue → Merge → Suppression → Nettoyage distant.

## Patterns valides

- P1 : Branche créée depuis `main` à jour, ancrage vérifié.
- P2 : Audit BOOT-3bis avant toute opération de fusion.
- P3 : `git log branche --not main` avant cherry-pick/merge.
- P4 : Stash des modifications non commitées avant checkout.
- P5 : Suppression de branche après merge confirmé sur `origin/main`.
- P6 : Un seul bail Swarm-Lease par repo à la fois.
- P7 : Preuve matérielle (hash SHA-256 + timestamp UTC) pour toute transition d'état.

## Anti-patterns bloquants

- AP1 : Rapprochement de branche sans vérification SOT (BOOT-5 manquant).
- AP2 : Fusion de branche en retard sur `main` (régression garantie).
- AP3 : Cherry-pick sans vérification de contenu unique.
- AP4 : Branche sans plan de merge, sans PR associée (orpheline).
- AP5 : Modifications non commitées avant checkout/fusion.
- AP6 : Fusion régressive (moins de fichiers sur branche que sur `main`).
- AP7 : Pas de gate JEVX avant transition SPLIT → SYNX.
- AP8 : Plusieurs sessions mutent le même repo sans bail Swarm-Lease.
- AP9 : Travail N+3 sans validation N+1 et N+4.
- AP10 : Déclaration de statut sans preuve matérielle.

## Artefacts M3 à articuler / créer / mettre à jour

### M3 BRANCHE — Registre des branches avec état
Champ : `nom_branche`, `ancrage_main`, `commits_uniques`, `statut` (SPLIT/JEVX/SYNX/ABANDON), `gate_jeux`, `preuve_sha256`.
Exemple : `skills/consolidate-perp-to-perplexity` → ABANDON (obsolète, 571 commits derrière).

### M3 TREE — Snapshot du graphe git à un instant T
Champ : `hash_ancrage`, `avance_main`, `retard_branche`, `dossiers_impacts`, `nb_fichiers_cible`.
Exemple : `main` 571 commits d'avance, `perfection/` 199 fichiers (main) vs 76 (branche).

### M3 SYNAPSE — Pont de transition entre états
Champ : `branche_source`, `état_avant`, `état_après`, `gate_validé`, `timestamp_utc`, `hash_sha256`.
Exemple : SPLIT → JEVX pour `skills/migrate-2026-05-26`, gate en attente de validation SOT.

### M3 DRIVER — Moteur d'exécution des transitions M3
Champ : `transition_id`, `branche`, `action`, `preuve_materielle`, `statut`, `couche_logique` (N+1..N+4).
Rôle : orchestrer le passage d'un état à l'autre avec preuve matérielle, bloquant si un gate N+1/N+4 n'est pas validé.

## Branches locales non mergeées (audit BOOT-3bis requis)

`agent/forensics-fix`, `agent/registry-sync`, `feat/bdcp-skills`, `feat/brgs-hooks-SKILLS`, `feat/citizen-registry-v7`, `feat/citizen-skills-cluster-a/b/d`, `feat/gericode-act-skills`, `feat/kilo-worktree-operator-skills`, `feat/m3-citizen-skills`, `feat/manifest-normalize-20260921`, `feat/r-rapide-recherche-env2-20261202`, `feat/registry-rebuild-20260921`, `feat/roadmap-phase2`, `feat/s7-biz-phase1-audits`, `feat/s8-biz-scan-phase2`, `feat/skills-agent-manager-pack-2`, `feat/skills-agent-manager-pack-2-wt`, `feat/skills-cluster-c-orchestrateur`, `feat/skills-kilo-worktree-operator`, `feat/skills-mistral`, `feat/skills-registry-reconciliation`, `feat/skills-worktree-crud`, `feat/skills-worktree-engineering`, `feat/wt-closeout-attestation`, `feature/env-capability-probe`, `feature/p15-skills-sync`, `fix/skills-brgs-separateur`.

## Plan d'action

1. Fermer/abandonner `skills/consolidate-perp-to-perplexity` (état ABANDON dans M3 BRANCHE).
2. Stasher les modifications non commitées sur `skills/migrate-2026-05-26` (`.kilo/plans/CLAWX-Validator/*`, `interception-log.txt`).
3. Auditer les 32 branches locales non mergeées via BOOT-3bis / `pr-lifecycle-gate`.
4. Créer/mettre à jour M3 BRANCHE, M3 TREE, M3 SYNAPSE, M3 DRIVER dans le registre DAX.
5. Institutionnaliser les gates JEVX avant toute transition SPLIT → SYNX.
6. Valider que `git log branche --not main` est exécuté avant tout cherry-pick/merge.

## Fichiers concernés

- `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\` (repo principal)
- `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB\known_repositories.yaml` (SOT)
- `D:\DO\WEB\TOOLS\L1-INFRA\TOPOS\registry\repos.json` (registre)
- `D:\DO\WEB\TOOLS\L1-INFRA\DAX\` (registre des registres, artefacts M3)
- `.kilo/plans/` (plan courant)

## Preuves requises avant validation

- `git log skills/consolidate-perp-to-perplexity --not main` → vide (confirmé).
- `git log main --oneline -- perfection/ | wc -l` → 199 fichiers sur main vs 76 sur branche (confirmé).
- Stash des modifications non commitées sur `skills/migrate-2026-05-26`.
- Preuve matérielle (hash SHA-256 + timestamp UTC) pour chaque transition d'état M3.

## Statut

Plan finalisé. Prêt pour mise en œuvre par un agent capable d'exécuter des commandes git et d'écrire dans le registre DAX.