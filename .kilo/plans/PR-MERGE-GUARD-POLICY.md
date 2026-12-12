# Politique PR Merge — Interdiction de merger sur main sans PR review

## Contexte
Toutes les branches feature du repo `gerivdb/SKILLS` ont des commits uniques (ahead=67–580) et un retard significatif vs origin/main (behind=643–1166). Un merge direct sur main sans review individuelle créerait des conflits massifs et une perte de contexte.

## Règle obligatoire

**Aucune branche feature ne peut être merger sur `main` sans une Pull Request individuelle.**

Chaque branche feature doit faire l'objet d'une PR distincte sur GitHub (via API directe, pas `gh CLI` — interdiction BDCP), avec :
1. Une inspection des conflits avant merge
2. Une résolution des conflits un par un
3. Une preuve DAX (`git_proofs`) de l'action de merge
4. Un hash SHA-256 + timestamp UTC de l'opération

## Interdictions

| Action | Statut | Raison |
|--------|--------|--------|
| `git merge <feature> --into main` directement | ❌ INTERDIT | Pas de review, pas de inspection des conflits |
| `git rebase <feature> --onto main` forcé | ❌ INTERDIT | Rebase forcé sans inspection des conflits |
| `git push origin main` sans PR | ❌ INTERDIT | Contourne le processus de review |
| Merge de plusieurs features en lot sur main | ❌ INTERDIT | Perte de traçabilité par branche |

## Procédure autorisée

Pour chaque branche feature :

```powershell
# 1. Vérifier dirty state (bloquant si non vide)
git status --short

# 2. Checkout de la branche feature
git checkout <branche-feature>

# 3. Fetch origin
git fetch origin

# 4. Merge origin/main dans la feature (résoudre les conflits sur la feature, pas sur main)
git merge origin/main

# 5. Pousser la feature vers origin
git push origin <branche-feature>

# 6. Créer une PR sur GitHub via API directe
#    POST https://api.github.com/repos/gerivdb/SKILLS/pulls
#    Authorization: token <TOKEN_KEYRING>

# 7. Review de la PR (inspection des changements, approbation)

# 8. Merger la PR sur main (via API GitHub, pas en local)
#    PUT https://api.github.com/repos/gerivdb/SKILLS/pulls/<N>/merge

# 9. Enregistrer la preuve DAX
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch main --action merge --status ok --details '{"pr": <N>, "source_branch": "<branche-feature>"}'
```

## Preuves DAX requises

Chaque merge sur main doit être enregistré dans la table `git_proofs` (DAX `skills_database.db`) avec :
- `action`: "merge"
- `branch`: "main"
- `sha256`: hash du commit de merge
- `timestamp-utc`: ISO-8601 UTC
- `skill`: `git-push-orchestrator` ou `git-remote-sync-manager`
- `citizen`: `git-push-sentinel`
- `details`: JSON avec le numéro de PR et la branche source

## Citoyens VEX concernés

- `git-push-sentinel` : validation avant push (remote, divergence, secrets, PR ouverte)
- `git-repo-guardian` : protection de la branche principale `main`
- `git-sync-daemon` : surveillance des dépôts, détection des tentatives de merge direct

## Références

- **Design** : `designs/git-push-orchestrator/design.yaml`
- **Design** : `designs/git-remote-sync-manager/design.yaml`
- **PRD-MOC** : `PRD-MOC-CDP-PRE-EXECUTION-GATE-...-GIT-FLOW-20261208.md`
- **Règle** : `git-remote-safety.md` (vérifier remote, branche, historique avant push)
