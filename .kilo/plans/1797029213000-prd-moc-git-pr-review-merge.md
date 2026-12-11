# Plan — PRD MOC + Skills PR (Review / Merge / Conflict-Resolver)

## Contexte

Le repo `gerivdb/SKILLS` (D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS) comporte 28 branches feature divergentes vs `origin/main` (ahead=67–590, behind=643–1166). Aucune n'est prête à merger directement. Politique décidée : **PR merge** (jamais rebase forcé), chaque branche fait l'objet d'une PR individuelle sur GitHub via API directe (interdiction de `gh CLI` — mode BDCP).

## Répertoires concernés (5 piliers)

| Pilier | Chemin | Rôle dans ce plan |
|--------|--------|-------------------|
| **Repo cible** | `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS` | Branches à merger, skills à créer |
| **Citizens VEX** | `D:\DO\WEB\TOOLS\L3-CITIZENS\CITIZENS` | Citizens `git-push-sentinel`, `git-repo-guardian`, `git-sync-daemon` |
| **Preuves DAX** | `D:\DO\WEB\TOOLS\L1-INFRA\DAX` | Table `git_proofs`, enregistrement preuves SHA-256 + UTC |
| **Règles L0** | `D:\DO\WEB\TOOLS\L0-CANON\RULES` | Règles de gouvernance applicables |
| **Méta-design** | `D:\DO\WEB\TOOLS\L0-CANON\unified-design` | PRD MOC, designs, skills, citizens, primitives |

## 1. PRD MOC à créer

### Fichier cible
`D:\DO\WEB\TOOLS\L0-CANON\unified-design\PRD-MOC\PRD-MOC-GIT-PR-REVIEW-MERGE-20261211.md`

### Contenu requis

**Frontmatter** :
```yaml
---
name: PRD-MOC-GIT-PR-REVIEW-MERGE
version: "1.0.0"
status: proposed
date: "2026-12-11"
intent_hash: 0xPRD_MOC_GIT_PR_REVIEW_MERGE_20261211
layer: L0
```

**Sections obligatoires** :

1. **Contexte** : 28 branches feature divergentes, politique PR merge, interdiction rebase forcé et `gh CLI`
2. **Objectifs** : zéro perte, zéro rebase forcé, traçabilité DAX, séparation des rôles, conformité ALFRED
3. **Périmètre** : inclus (open PR via API, review, merge via API, preuves DAX, dirty state, taxonomie ALFRED) / exclus (push direct main, rebase forcé, suppression sans push, `gh CLI`)
4. **Compétences L4** : `git-pr-reviewer`, `git-pr-merger`, `git-pr-conflict-resolver` — chemins dans unified-design/skills et L4-TOOLS/SKILLS
5. **Citizens VEX** : `git-push-sentinel`, `git-repo-guardian`, `git-sync-daemon` (existant dans L3-CITIZENS/CITIZENS)
6. **Prérequis techniques** : token GitHub keyring, API GitHub, branches conformes ALFRED (fait), upstreams (fait), main sync (fait), dirty state propre (fait)
7. **Preuves DAX** : table `git_proofs`, champs `repo`, `branch`, `action` (pr-create, pr-review, pr-merge), `sha256`, `timestamp_utc`, `skill`, `citizen`, `status`, `details`
8. **Garde-fous** : 6 gardes-fous (pas de push direct main, pas de rebase forcé, pas de suppression sans push, dirty state, taxonomie ALFRED, preuve DAX)
9. **Designs parents** : `git-upstream-remediation`, `git-push-orchestrator`, `git-branch-lifecycle`, `git-remote-sync-manager`, `pr-review-resolver-design`, `pr-merge-strategy`
10. **Règles transversales** : `git-remote-safety`, `git-atomic-commit`, `zero-manual-proper-name`, `adr-governance-gate`, `no-silent-import-masking`
11. **Plan de rollout** : 28 branches traitées une par une (checkout, fetch, merge origin/main, push, open PR, review, merge PR, preuve DAX)
12. **Critères de validation** : PRD MOC créé, 3 skills créés, citizens vérifiés, preuves DAX, 28 PR mergeées, main synchronisé, aucune suppression sans push
13. **Risques et atténuation** : 28 PRs parallèles, token manquant, conflits non résolus, push bloqué, dirty state
14. **Références** : ADR Chromium Profile2, ADR DAX coordination, PRD MOC Git Flow, PRD MOC Close-out, règles git-remote-safety et zero-manual-proper-name

## 2. Skills L4 à créer

### 2.1 git-pr-reviewer

**Unified-Design** : `D:\DO\WEB\TOOLS\L0-CANON\unified-design\skills\git-pr-reviewer\SKILL.md`
**L4-TOOLS** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\git-pr-reviewer\SKILL.md`

**Rôle** : Ouvrir une PR via API GitHub directe, inspecter les diffs, valider que les conflits sont résolus.

**Contenu SKILL.md requis** :
- name, description, version, status, layer, intent_hash
- triggers : "open PR", "ouvrir pull request", "git-pr-reviewer"
- inputs : repo_path, branch_name, target_branch (main), token_source (keyring)
- outputs : pr_number, pr_url, pr_status, proof_dax
- tools : python, git, curl/requests
- governance : adr, design references, primitives, citizens
- Process : vérifier dirty state → fetch origin → merge origin/main dans feature → push feature → POST /repos/gerivdb/SKILLS/pulls via API → enregistrer preuve DAX

### 2.2 git-pr-merger

**Unified-Design** : `D:\DO\WEB\TOOLS\L0-CANON\unified-design\skills\git-pr-merger\SKILL.md`
**L4-TOOLS** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\git-pr-merger\SKILL.md`

**Rôle** : Merger une PR sur `main` via API GitHub (PUT /merges), vérifier le résultat, enregistrer preuve DAX.

**Contenu SKILL.md requis** :
- name, description, version, status, layer, intent_hash
- triggers : "merge PR", "merger pull request", "git-pr-merger"
- inputs : repo_path, pr_number, target_branch (main), token_source
- outputs : merge_commit_sha, merge_status, proof_dax
- Process : vérifier PR approuvée → vérifier pas de conflit → PUT /repos/gerivdb/SKILLS/pulls/<N>/merge → vérifier statut → enregistrer preuve DAX

### 2.3 git-pr-conflict-resolver

**Unified-Design** : `D:\DO\WEB\TOOLS\L0-CANON\unified-design\skills\git-pr-conflict-resolver\SKILL.md`
**L4-TOOLS** : `D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\git-pr-conflict-resolver\SKILL.md`

**Rôle** : Assister à la résolution de conflits un par un sur une branche feature (avant push).

**Contenu SKILL.md requis** :
- name, description, version, status, layer, intent_hash
- triggers : "resolver conflit", "resolve conflict", "git-pr-conflict-resolver"
- inputs : repo_path, branch_name, target_branch (main)
- outputs : conflicts_resolved, files_resolved, proof_dax
- Process : checkout feature → merge origin/main → lister conflits → pour chaque conflit, choisir stratégie (ours/theirs/manual) → committer → push → enregistrer preuve DAX

## 3. Citizens VEX (L3-CITIZENS\CITIZENS)

### Existant à réutiliser (VÉRIFIER)
| Citizen | Chemin | Rôle |
|---------|--------|------|
| `git-push-sentinel` | `L3-CITIZENS\CITIZENS\git-push-sentinel/` | Validation avant push (remote, divergence, secrets, PR ouverte) |
| `git-repo-guardian` | `L3-CITIZENS\CITIZENS\git-repo-guardian/` | Protection de la branche principale `main` |
| `git-sync-daemon` | `L3-CITIZENS\CITIZENS\git-sync-daemon/` | Surveillance dépôts, déclenche auto-commit |

### À créer si absent
| Citizen | Chemin | Rôle |
|---------|--------|------|
| `git-pr-sentinel` | `L3-CITIZENS\CITIZENS\git-pr-sentinel/` | Surveillance des PR ouvertes, alerte sur PR sans activité |

## 4. Preuves DAX (L1-INFRA\DAX)

### Base de données
`D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db`

### Table `git_proofs`
Champs requis :
- `repo` (TEXT)
- `branch` (TEXT)
- `action` (TEXT) — valeurs : commit, push, merge, create, delete, pr-create, pr-review, pr-merge
- `sha256` (TEXT)
- `timestamp_utc` (TEXT, ISO-8601)
- `skill` (TEXT)
- `citizen` (TEXT)
- `status` (TEXT) — valeurs : ok, blocked, failed
- `details` (TEXT, JSON)

### Script d'enregistrement
`D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py` (existant, vérifier interface)

### Interface confirmée
```powershell
python record_git_proof.py --repo SKILLS --branch <branche> --action <action> --sha256 <hash> --timestamp-utc <ISO-8601> --skill <skill> --citizen <citizen> --status ok --details <JSON>
```

## 5. Règles L0 (L0-CANON\RULES)

| Règle | Chemin | Application dans ce plan |
|-------|--------|-------------------------|
| `git-remote-safety` | `RULES/` | Vérifier remote URL, branche, historique distant avant push |
| `git-atomic-commit` | `RULES/` | Max 3 fichiers par commit, message conventional |
| `zero-manual-proper-name` | `RULES/` | Noms propres depuis `known_repositories.yaml` uniquement |
| `adr-governance-gate` | `RULES/` | ADR requis si impact transverse (création de skills PR) |
| `no-silent-import-masking` | `RULES/` | Fail hard sur import manquant (pas de try/except silencieux) |
| `zero-manual-proper-name` | `RULES/` | Interdiction de saisir manuellement un nom propre |

## 6. Ordre de rollout (28 branches)

### Prérequis (avant toute PR)
1. Créer le PRD MOC dans `unified-design/PRD-MOC/`
2. Créer les 3 skills dans `unified-design/skills/` et `L4-TOOLS/SKILLS/`
3. Vérifier les citizens VEX dans `L3-CITIZENS/CITIZENS/`
4. Extraire le token GitHub du keyring : `python -c "import keyring; print(keyring.get_password('gh:github.com','user'))"`
5. Tester l'API GitHub : `curl -H "Authorization: token <TOKEN>" https://api.github.com/user`

### Par branche (28 fois, séquentiellement)
```
1. Vérifier dirty state (git status --short — bloquant si non vide, sauf interception-log.txt ignoré)
2. git checkout <branche>
3. git fetch origin
4. git merge origin/main  (résoudre conflits sur la feature)
   → Si conflit : utiliser git-pr-conflict-resolver, résoudre un par un, committer
5. git push origin <branche>
6. git-pr-reviewer : ouvrir PR via POST /repos/gerivdb/SKILLS/pulls
7. Review PR : inspection des diffs, validation des conflits résolus
8. git-pr-merger : PUT /repos/gerivdb/SKILLS/pulls/<N>/merge
9. Enregistrer preuve DAX : action=pr-merge, skill=git-pr-merger, citizen=git-push-sentinel
10. Passer à la branche suivante
```

### Ordre recommandé
Par `ahead` croissant (moins de commits = moins de conflits potentiels) :
1. `feat/s8-biz-scan-phase2-001` (ahead=67)
2. `feat/skills-mistral-001` (ahead=69)
3. `feat/p15-skills-sync-001` (ahead=107)
4. `feat/env-capability-probe-001` (ahead=95)
... et ainsi de suite.

## 7. Critères de validation (Definition of Done)

- [ ] PRD MOC `PRD-MOC-GIT-PR-REVIEW-MERGE-20261211.md` créé dans `unified-design/PRD-MOC/`
- [ ] Skill `git-pr-reviewer` créé dans `unified-design/skills/` et `L4-TOOLS/SKILLS/`
- [ ] Skill `git-pr-merger` créé dans `unified-design/skills/` et `L4-TOOLS/SKILLS/`
- [ ] Skill `git-pr-conflict-resolver` créé dans `unified-design/skills/` et `L4-TOOLS/SKILLS/`
- [ ] Citizens VEX `git-push-sentinel`, `git-repo-guardian`, `git-sync-daemon` vérifiés dans `L3-CITIZENS/CITIZENS/`
- [ ] Preuves DAX enregistrées pour chaque action PR (pr-create, pr-review, pr-merge)
- [ ] 28 branches feature ont une PR ouverte et mergeée sur `main`
- [ ] `main` reste synchronisé (ahead=0, behind=0 après tous les merges)
- [ ] Aucune branche supprimée sans push préalable vers `origin`
- [ ] Hash SHA-256 + timestamp UTC pour chaque preuve DAX

## 8. Questions ouvertes (à valider avant implémentation)

1. Quel reviewer pour chaque PR ? (auto-approbation ou humain désigné ?)
2. Ordre de priorité des 28 branches ? (par ahead croissant ? par ancienneté ? par domaine ?)
3. Politique de conflit : accepter `theirs` ou résolution manuelle au cas par cas ?
4. Les PR doivent-elles attendre des checks CI avant merge ?
5. Token GitHub disponible dans le keyring ?

## 9. Contraintes de permission (Architect → Code)

L'agent code ne peut écrire que dans `.kilo/plans/`. La création effective des fichiers dans `unified-design/`, `L3-CITIZENS/CITIZENS/`, `L1-INFRA/DAX/`, `L0-CANON/RULES/` et `L4-TOOLS/SKILLS/` nécessite soit :
- Une permission d'écriture élargie
- Ou un autre agent avec les permissions appropriées

Ce plan sert de spécification complète pour cette implémentation.
