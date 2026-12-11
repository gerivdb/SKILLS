# Gate JEVX — Institutionnalisation de la transition SPLIT → SYNX

## Objet

Empêcher toute fusion de branche obsolète, régressive ou sans valeur ajoutée (cas `skills/consolidate-perp-to-perplexity` : 571 commits derrière `main`, 0 commit cherry-pickable, fusion régressive impossible).

## Gate JEVX — Checklist obligatoire avant toute transition SPLIT → SYNX

### Étape J-1 — Vérification SOT (BOOT-5 / N+1)
- [ ] `known_repositories.yaml` consulté : le repo cible est répertorié
- [ ] `local_path` présent et sous une strate L* valide
- [ ] Aucun clone illégitime hors strate L*

### Étape J-2 — Audit branches orphelines (BOOT-3bis / N+4)
- [ ] `git branch --merged main` listé
- [ ] `git branch --no-merged main` listé
- [ ] Chaque branche non mergeée vérifiée : `git log main..<branche> --oneline`
- [ ] Branches couvertes par main signalées pour suppression

### Étape J-3 — Invariant de non-régression (ARCH-3)
- [ ] Comparer le nombre de fichiers du dossier cible sur la branche vs sur `main`
- [ ] Si branche < main sur le dossier cible → **BLOQUER** (fusion régressive)

### Étape J-4 — Invariant de contenu unique (ARCH-4)
- [ ] Exécuter `git log <branche> --not main`
- [ ] Si vide → **BLOQUER** (aucun commit unique cherry-pickable)
- [ ] Si non vide → examiner chaque commit unique

### Étape J-5 — Invariant d'ancrage sur main (ARCH-2)
- [ ] Vérifier que la branche a été créée depuis `main` à jour
- [ ] Si ancêtre commun vieux (> 50 commits derrière) → **BLOQUER** ou rebase requis

### Étape J-6 — Propreté avant checkout/fusion (ARCH-5)
- [ ] `git status --short` vérifié
- [ ] Modifications non commitées stashées ou committées avant tout checkout

### Étape J-7 — Swarm-Lease exclusif (ECOSY-1)
- [ ] Bail Swarm-Lease pris sur {repo × périmètre} avant toute mutation
- [ ] Aucun autre bail actif sur le même périmètre

### Étape J-8 — Preuve matérielle (ECOSY-4 / DAO-001)
- [ ] Hash SHA-256 + timestamp UTC généré pour la décision
- [ ] Entrée dans `m3_synapses` (état avant → état après)
- [ ] Entrée dans `proofs` (details, hash, timestamp)

## Décision JEVX possible

| Résultat des checks | Décision | Action |
|---------------------|----------|--------|
| Tous OK, commits uniques, pas de régression | **MERGE** | Transition SPLIT → SYNX autorisée |
| Commits uniques mais régression dossier | **REWORK** | Rebase sur main demandé |
| 0 commit unique (git log --not main vide) | **ABANDON** | Fermeture de branche, pas de merge |
| Branche en retard > 50 commits sur main | **REBASE** | Rebase sur main avant toute décision |
| SOT non vérifiée | **BLOQUER** | Arrêt, vérifier BOOT-5 d'abord |

## Application immédiate à `skills/consolidate-perp-to-perplexity`

- J-1 : SOT OK (repo SKILLS répertorié)
- J-2 : Branche non mergeée, 0 commit unique vs main
- J-3 : `perfection/` 76 fichiers sur branche vs 199 sur main → RÉGRESSION
- J-4 : `git log branche --not main` vide → 0 commit unique
- J-5 : Ancêtre `0570fc4`, 571 commits derrière → OBSOLÈTE
- J-6 : Stash effectué sur branche courante
- J-7 : Bail Swarm-Lease non requis (abandon, pas de mutation)
- J-8 : Preuve matérielle insérée dans DAX (proofs + m3_synapses + m3_branches + m3tree_trees)

**Décision JEVX : ABANDON_IMMEDIAT.** Branche fermée localement et à distance.

## M3 DRIVER — Orchestration

Le M3 DRIVER bloque toute transition SPLIT → SYNX si une étape J-1 à J-8 échoue. La preuve matérielle (hash SHA-256 + timestamp UTC) est inscrite dans `proofs` et `m3_synapses` avant toute autorisation de merge.
