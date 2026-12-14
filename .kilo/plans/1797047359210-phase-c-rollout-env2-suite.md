# Plan — Phase C Suite : Rollout ENV2 (recommandations post-bilan)

## Contexte
Bilan Phase C terminé : 14 PR mergées via API GitHub (mode BDCP, zéro `gh CLI`) sur 9 repos, ~42 preuves DAX (pr-create / pr-review / pr-merge) avec SHA-256 + timestamp UTC. Pipeline validé : checkout → merge origin/main → push → PR API → review → merge → DAX proof.

Repos non traités / blocages identifiés :
- **RULES** : régression architecturale (suppression lecture dynamique TOPOS + vérification DAX), non committé.
- **CURX** : ~60 suppressions (D), nettoyage massif non atomique, trop risqué.
- **TRIX** : branche `trix/phase1-wazaa-integration` ahead=498, trop volumineux pour un seul cycle.
- **Mnemo** : changements non audités (.githooks, docs, src), inspection fichier par fichier requise.

## Objectif
Traiter les 4 recommandations restantes selon le pipeline BDCP éprouvé, en respectant :
- Mode BDCP uniquement (API GitHub directe, token keyring, zéro `gh CLI`)
- Commits atomiques (≤ 3 fichiers par commit, message conventional commits)
- Preuves DAX (`--auto`) sur chaque PR create / review / merge
- Pre-flight : `git remote -v`, `git branch`, `git log origin/main --oneline -5`
- Interdiction de force push sans vérification des étapes 1-3

## Tâches

### T1 — RULES : restaurer la lecture dynamique TOPOS (SOT) + vérification DAX
**Repo cible** : `gerivdb/RULES` (local sous `D:\DO\WEB\TOOLS\L0-CANON\GOVERNANCE-HUB` ou strate L0 applicable)

Étapes :
1. `git -C <repo_rules> status --short` et `git -C <repo_rules> diff --stat` pour identifier les modifications non committées.
2. Identifier la suppression de la lecture dynamique TOPOS (SOT) et de la vérification DAX.
3. Créer une branche `feat/rules-restore-topos-dax-read` depuis `main`.
4. Restaurer le code de lecture dynamique TOPOS (SOT) et la vérification DAX.
5. Commit atomique (1-3 fichiers) : `feat(rules): restore dynamic TOPOS (SOT) read + DAX check`.
6. `git -C <repo_rules> remote -v` → vérifier remote `gerivdb/RULES`.
7. `git -C <repo_rules> branch` → vérifier sur branche feature.
8. `git -C <repo_rules> log origin/main --oneline -5` → vérifier historique distant.
9. `git -C <repo_rules> push origin feat/rules-restore-topos-dax-read`.
10. Créer la PR via API GitHub directe (token keyring) : `POST /repos/gerivdb/RULES/pulls`.
11. Review : vérifier `git diff main...branche`.
12. Merger via API : `PUT /repos/gerivdb/RULES/pulls/<N>/merge`.
13. Enregistrer preuve DAX (`record_cdp_proof.py` / `--auto`) : pr-create, pr-review, pr-merge.
14. Nettoyer branche locale et distante après merge.

### T2 — CURX : décomposition du nettoyage en commits atomiques (≤ 3 fichiers)
**Repo cible** : `gerivdb/CURX`

Étapes :
1. `git -C <repo_curx> status --short` → lister les ~60 suppressions (D).
2. Créer une branche `feat/curx-cleanup-atomic` depuis `main`.
3. Grouper les suppressions par lots de ≤ 3 fichiers liés (même dossier / même fonctionnalité).
4. Pour chaque lot : `git add <fichier1> <fichier2> <fichier3>` → `git commit -m "chore(curx): remove obsolete <group> (<n>/<m>)"`.
5. Répéter jusqu'à épuisement des ~60 suppressions.
6. Pre-flight remote/branch/log avant push.
7. `git -C <repo_curx> push origin feat/curx-cleanup-atomic`.
8. Créer PR via API GitHub directe.
9. Review : vérifier `git diff main...branche` (pas de suppression de fichier utile).
10. Merger via API.
11. Preuves DAX sur chaque PR (create / review / merge).
12. Nettoyer branches.

### T3 — TRIX phase1 : scinder `trix/phase1-wazaa-integration` (ahead=498) en sous-branches
**Repo cible** : `gerivdb/TRIX`

Étapes :
1. `git -C <repo_trix> log --oneline main..trix/phase1-wazaa-integration | wc -l` → confirmer ~498 commits uniques.
2. `git -C <repo_trix> log --oneline --name-only main..trix/phase1-wazaa-integration` → identifier les groupings logiques (fonctionnalités, dossiers, modules).
3. Créer des sous-branches depuis `main` : `feat/trix-phase1-wazaa-part-1`, `part-2`, etc., chacune avec un périmètre cohérent (≤ quelques dizaines de commits).
4. Pour chaque sous-branche : cherry-pick ou rebase interactif des commits concernés depuis `trix/phase1-wazaa-integration`.
5. Push chaque sous-branche, créer PR individuelle via API GitHub directe.
6. Review + merge chaque PR individuellement.
7. Preuves DAX sur chaque PR.
8. Une toutes les sous-branches mergées, évaluer si `trix/phase1-wazaa-integration` peut être supprimée (reflog vérifié avant suppression).

### T4 — Mnemo : audit fichier par fichier avant commit
**Repo cible** : `gerivdb/Mnemo`

Étapes :
1. `git -C <repo_mnemo> status --short` → lister tous les fichiers modifiés (.githooks, docs, src).
2. Pour chaque fichier modifié : `git -C <repo_mnemo> diff <fichier>` → inspecter le contenu.
3. Vérifier absence de secrets (clés API, tokens, mots de passe) dans les diffs.
   - Si secret détecté : ne PAS committer, signaler, retirer le secret avant tout commit.
4. Vérifier que les modifications sont cohérentes et utiles (pas de régression).
5. Créer branche `feat/mnemo-audit-cleanup` depuis `main`.
6. Commits atomiques (≤ 3 fichiers) par groupe logique (ex: `.githooks`, `docs/`, `src/`).
7. Pre-flight remote/branch/log avant push.
8. Push, PR API, review, merge.
9. Preuves DAX.
10. Nettoyer branches.

## Contraintes globales (BDCP)
- Zéro `gh CLI`, zéro `gh pr`, zéro GitHub Actions, zéro interface web GitHub.
- Création et merge de PR exclusivement via API GitHub directe avec token keyring.
- `git push` sans `--force` sauf vérification étapes 1-3 et intention explicite.
- Explicit Path Compliance : chemins absolus, pas de substitution par défaut.
- Shell-only : appels `.ps1` via `cmd /c`, jamais `pwsh -File` direct.
- Pre-flight singleton sur port TCP si un service lie un port (Win32 Singleton Bind).

## Validation (Definition of Done)
- [ ] RULES : lecture dynamique TOPOS + vérification DAX restaurée, PR mergée, preuve DAX enregistrée.
- [ ] CURX : ~60 suppressions committées par lots atomiques ≤ 3 fichiers, PR mergée, preuve DAX.
- [ ] TRIX phase1 : `trix/phase1-wazaa-integration` scindé en sous-branches, chaque sous-branche PR mergée, preuve DAX.
- [ ] Mnemo : audit fichier par fichier terminé, absence de secrets confirmée, commits atomiques, PR mergée, preuve DAX.
- [ ] Aucune branche orpheline laissée sans PR (PR Lifecycle Gate appliqué en fin de session).

## Risques
- RULES : régression si la restauration est incomplète → revue croisée du diff avant merge.
- CURX : suppression de fichier utile si lot mal groupé → vérification `git diff main...branche` obligatoire.
- TRIX : conflits de cherry-pick entre sous-branches → resolver un par un, pas de force push.
- Mnemo : secrets accidentels → scan des diffs avant tout `git add`.

## Livrable attendu
Plan finalisé prêt à être exécuté par un agent d'implémentation (pas de modification de source par cet agent).