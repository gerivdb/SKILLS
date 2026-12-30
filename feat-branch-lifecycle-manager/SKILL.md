---
name: feat-branch-lifecycle-manager
description: >
  Orchestre le cycle de vie complet et obligatoire d'une branche feat :
  creation depuis main, enregistrement dans le registre de suivi, ouverture
  de PR via API GitHub directe (pas de gh CLI, pas de web), review, merge,
  et nettoyage post-merge. Interdit le travail sur main et l'emploi de
  --no-verify (sauf dernier recours + HITL explicite + preuve DAX).
version: "1.0.0"
status: active
layer: L4
intent_hash: 0xSKILL_FEAT_BRANCH_LIFECYCLE_20261230
triggers:
  - "creer branche feat"
  - "cycle de vie feat"
  - "feat pipeline"
  - "resolution branche feat"
  - "merge PR feat"
  - "workflow feat obligatoire"
inputs:
  - type: repo_path
    description: "Chemin absolu du depot git cible"
  - type: branch_name
    description: "Nom de la branche feat (taxonomie ALFRED: feat/<jurisdiction>-<slug>-<id>)"
  - type: intent_hash
    description: "IntentHash associe a la branche (obligatoire)"
  - type: target_branch
    description: "Branche cible (defaut: main)"
outputs:
  - type: branch_created
    description: "Branche feat creee depuis main a jour"
  - type: branch_registered
    description: "Branche enregistre dans .kilo/registres/branches-feat.yaml"
  - type: pr_number
    description: "Numero de la PR ouverte sur GitHub"
  - type: pr_url
    description: "URL de la PR ouverte"
  - type: merge_status
    description: "Statut du merge (merged/blocked/failed)"
  - type: proof_dax
    description: "Enregistrements DAX git_proofs (feat-create, feat-register, pr-create, pr-review, pr-merge, feat-cleanup)"
tools:
  - powershell
  - git
  - python
  - requests
governance:
  adr: ADR-GOVERNANCE-GATE
  adr: ADR-2026-08-08-AGENTIC-GIT-WORKFLOW
  primitive: git-pr-api-primitive
  primitive: git-dax-proof-primitive
  primitive: git-branch-taxonomy-validate
  primitive: git-dirty-state-check
  citizen: git-push-sentinel
  citizen: git-repo-guardian
---
# Skill : Feat Branch Lifecycle Manager

## Objectif

Imposer comme **bonne pratique obligatoire** le workflow feat-only :
aucune mutation ne se fait directement sur `main`. Toute modification passe
par une branche `feat/*` dédiée, une Pull Request reviewée et mergée via
l'API GitHub directe, puis un nettoyage de la branche feat.

Ce skill coordonne les skills existants (`git-workflow-enforcer`,
`git-pr-pipeline-manager`, `git-pre-push-routine`) en une procedure
metapoietique unifiee, memorisee dans les repos de memoire procedurale
(HERMES, MIMIR, Mnemo/Mmemos).

## Regles obligatoires

### R-1 — Travail sur main interdit (bloquant)
Interdit de committer ou de pousser directement sur `main`. Toute mutation
doit etre realisee sur une branche `feat/*` creee depuis `main` a jour.

### R-2 — Creation de branche feat obligatoire
Avant toute modification, creer une branche feat depuis `main` :
```powershell
git fetch origin
git checkout main
git pull origin main
git checkout -b feat/<jurisdiction>-<slug>-<id>
```
La taxonomie ALFRED s'applique : `^[a-z]+/<jurisdiction>-<slug>-<\d+>$`
(ex: `feat/env2-dom-control-001`). Jurisdictions autorisees :
`feat`, `fix`, `chore`, `ops`, `hotfix`, `release`.

### R-3 — IntentHash obligatoire
Chaque branche feat doit porter un IntentHash declare dans son premier
commit. Absence d'IntentHash = rejet du commit.

### R-4 — Atomicite
Maximum 3 fichiers modifies entre deux commits (regle Git Atomic Commit).

### R-5 — Registre de suivi des branches feat
Chaque branche feat creee doit etre enregistre dans
`.kilo/registres/branches-feat.yaml` du depot cible avec :
- nom de branche, IntentHash, date de creation, statut (ouverte/mergee/fermee),
- PR numero, SHA du merge, preuve DAX.

### R-6 — PR via API GitHub directe (BDCP)
Ouverture, review et merge d'une PR exclusivement via l'API GitHub directe
(token keyring). Interdiction de `gh CLI`, d'interface web GitHub, de
GitHub Actions. Conforme à bdcp-github-api-fallback.md.

### R-7 — Interdiction de --no-verify (sauf dernier recours)
`git push --no-verify` est **interdit par defaut**. Il ne peut etre
employe qu'en dernier recours, avec :
- un ordre utilisateur explicite et ecrit,
- une verification prealable des étapes 1-6 du Git Remote Safety,
- une preuve DAX enregistree (action=`no-verify-last-resort`).

### R-8 — Nettoyage post-merge obligatoire
Des que la PR est mergée, la branche feat doit etre supprimee :
- localement : `git branch -d feat/<...>`
- distantement : `git push origin --delete feat/<...>`
- registre mis a jour : statut `fermee`
- preuve DAX : action=`feat-cleanup`

### R-9 — Preuve DAX a chaque etape
Chaque etape du cycle de vie enregistre une preuve dans DAX
(table `proofs`, WAL 0x243) avec : action, branche, IntentHash,
SHA-256, timestamp UTC, skill, citizen, statut.

## Processus (7 etapes)

### ETAPE-1 — Gate pre-creation (verifier qu'on n'est pas sur main)
```powershell
$current = git branch --show-current
if ($current -eq 'main') {
    Write-Output "BLOQUANT: Travail sur main interdit. Creer une branche feat d'abord."
    exit 1
}
```

### ETAPE-2 — Creer la branche feat depuis main a jour
```powershell
git fetch origin
git checkout main
git pull origin main
git checkout -b feat/<jurisdiction>-<slug>-<id>
```

### ETAPE-3 — Valider taxonomie ALFRED + IntentHash
Verifier que le nom de branche matche `^[a-z]+/<jurisdiction>-<slug>-<\d+>$`
et que le premier commit contient l'IntentHash.

### ETAPE-4 — Enregistrer dans le registre de branches feat
Fichier `.kilo/registres/branches-feat.yaml` :
```yaml
- branch: feat/env2-dom-control-001
  intent_hash: 0xINTENT_DOM_CONTROL_20261230
  created_utc: "2026-12-30T19:00:00Z"
  status: ouverte
  pr_number: null
  merge_sha: null
  repo: VEX
```

### ETAPE-5 — Ouvrir la PR via API GitHub directe
Invoquer `git-pr-pipeline-manager` (ETAPE-2 opening) ou l'API directe :
```python
import requests, keyring
token = keyring.get_password("gh:github.com", "user")
headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
payload = {"title": "...", "head": branch, "base": "main", "body": "..."}
resp = requests.post(f"https://api.github.com/repos/gerivdb/<repo>/pulls", headers=headers, json=payload)
```

### ETAPE-6 — Review + merge
- Verifier `state == "open"` et `mergeable != false` (diffs inspectes).
- Merger via `PUT /repos/gerivdb/<repo>/pulls/{N}/merge` (merge_method: merge).

### ETAPE-7 — Nettoyage + fermeture registre
```powershell
git checkout main
git pull origin main
git branch -d feat/<jurisdiction>-<slug>-<id>
git push origin --delete feat/<jurisdiction>-<slug>-<id>
# Mettre a jour .kilo/registres/branches-feat.yaml : status = fermee
```

### ETAPE-8 — Preuves DAX
Enregistrer a chaque etape : `feat-create`, `feat-register`, `pr-create`,
`pr-review`, `pr-merge`, `feat-cleanup`.

## Anti-patterns bloquants

- Commit sur `main` → BLOCKING (regle R-1)
- Push direct sur main sans PR → BLOCKING (regle R-6)
- `--no-verify` sans ordre explicite + dernier recours + preuve → BLOCKING (regle R-7)
- Branche feat non fermee apres merge (branche orpheline) → BLOCKING (regle R-8)
- Oubli de l'enregistrement DAX → echec silencieux non auditable (regle R-9)
- Branche feat sans IntentHash → rejet du commit (regle R-3)

## Memoire procedurale

Cette procedure doit etre memorisee dans :
- HERMES (L0-CANON\HERMES\USER.md + MEMORY.md) : regle feat-only + PR lifecycle obligatoire
- MIMIR (L3-CITIZENS\MIMIR\memory\wal\) : entree de procedure horodatee
- Mnemo/Mmemos (L4-TOOLS\Mnemo\) : cache semantique de la procedure

## References

- Skill : `git-workflow-enforcer` (interdit travail sur main)
- Skill : `git-pr-pipeline-manager` (cycle de vie PR via API GitHub)
- Skill : `git-pre-push-routine` (audit pre-push)
- Regle : `git-remote-safety.md` (verification remote avant push)
- Regle : `bdcp-github-api-fallback.md` (API GitHub directe, pas gh)
- Regle : `no-double-charge.md` (interdiction de retourner la charge)
- Taxonomie ALFRED : `^[a-z]+/<jurisdiction>-<slug>-<\d+>$`
