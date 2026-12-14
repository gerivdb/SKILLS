---
name: git-pr-reviewer
description: >
  Ouvrir une PR via API GitHub directe (token keyring), inspecter les diffs,
  valider que les conflits sont résolus, et enregistrer la preuve DAX.
version: "1.0.0"
status: active
layer: L0
intent_hash: 0xSKILL_GIT_PR_REVIEWER_20261211
triggers:
  - "open PR"
  - "ouvrir pull request"
  - "git-pr-reviewer"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: branch_name
    description: "Nom de la branche feature source de la PR"
  - type: target_branch
    description: "Branche cible (défaut: main)"
  - type: token_source
    description: "Source du token GitHub (keyring)"
outputs:
  - type: pr_number
    description: "Numéro de la PR ouverte sur GitHub"
  - type: pr_url
    description: "URL de la PR ouverte"
  - type: pr_status
    description: "Statut de la PR (open, merged, closed)"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=pr-create, pr-review)"
tools:
  - python
  - git
  - requests
governance:
  adr: ADR-GOVERNANCE-GATE
  design: pr-review-resolver-design
  design: git-push-orchestrator
  primitive: git-pr-api-primitive
  primitive: git-dax-proof-primitive
  citizen: git-push-sentinel
  citizen: git-repo-guardian
---
# Skill : Git PR Reviewer

## Description

Ouvrir une Pull Request sur GitHub via l'API directe (token keyring, interdiction de `gh CLI`), inspecter les diffs, valider que les conflits sont résolus, et enregistrer la preuve DAX. Support multi-repo (le nom du dépôt provient de `known_repositories.yaml`, pas de saisie manuelle).

## When to use

- Avant tout merge PR sur `main`, ouvrir une PR depuis la branche feature.
- Inspecter les diffs de la PR pour valider la résolution des conflits.
- Enregistrer la preuve DAX après ouverture de PR et après review.

## Process

### ÉTAPE-1 — Vérifier dirty state (bloquant)

```powershell
$status = git status --short
if ($status) {
    Write-Output "BLOQUANT: Dépôt dirty détecté avant ouverture de PR"
    exit 1
}
```

### ÉTAPE-2 — Fetch origin et vérifier la branche

```powershell
git fetch origin
```

### ÉTAPE-3 — Ouvrir la PR via API GitHub

```python
import requests, keyring, json

token = keyring.get_password("gh:github.com", "user")
headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}
payload = {
    "title": f"feat: merge {branch_name} into {target_branch}",
    "head": branch_name,
    "base": target_branch,
    "body": "PR ouverte via API GitHub (mode BDCP, pas de gh CLI)"
}
resp = requests.post(
    f"https://api.github.com/repos/gerivdb/<repo>/pulls",
    headers=headers,
    json=payload
)
resp.raise_for_status()
pr_data = resp.json()
pr_number = pr_data["number"]
pr_url = pr_data["html_url"]
```

### ÉTAPE-4 — Review PR (inspection des diffs + vérification mergeable auto)

```python
diff_resp = requests.get(
    f"https://api.github.com/repos/gerivdb/<repo>/pulls/{pr_number}",
    headers=headers
)
pr_detail = diff_resp.json()
if pr_detail.get("mergeable") is False:
    raise SystemExit(f"PR #{pr_number} a des conflits non résolus — résolution requise avant merge")
files_resp = requests.get(
    f"https://api.github.com/repos/gerivdb/<repo>/pulls/{pr_number}/files",
    headers=headers
)
changed_files = files_resp.json()
```

### ÉTAPE-5 — Enregistrer preuve DAX (pr-create + pr-review)

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo <repo> --branch <branch_name> --action pr-create --auto --skill git-pr-reviewer --citizen git-push-sentinel --status ok --details '{"pr_number":<N>,"pr_url":"<url>"}'
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo <repo> --branch <branch_name> --action pr-review --auto --skill git-pr-reviewer --citizen git-push-sentinel --status ok --details '{"pr_number":<N>,"review_status":"approved"}'
```

## Usage

```powershell
# Via le skill router
skill-router.ps1 --skill git-pr-reviewer --repo SKILLS --branch feat/xxx --target-branch main
```

## Anti-patterns

- Utiliser `gh CLI` pour ouvrir une PR (interdit, mode BDCP).
- Ouvrir une PR sans avoir vérifié le dirty state.
- Ouvrir une PR sans avoir inspecté les diffs.
- Oublier l'enregistrement de preuve DAX.

## References

- **Design** : `designs/pr-review-resolver-design/`
- **Design** : `designs/git-push-orchestrator/`
- **Citizen** : `citizens/git-push-sentinel/validate.py`
- **Citizen** : `citizens/git-repo-guardian/scan.py`
