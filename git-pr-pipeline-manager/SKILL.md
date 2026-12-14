---
name: git-pr-pipeline-manager
description: >
  Gère le cycle de vie complet d'une PR via API GitHub directe (open, review,
  check mergeable, merge, close). Interdiction de gh CLI (mode BDCP).
version: "1.0.0"
status: active
layer: L4
intent_hash: 0xSKILL_GIT_PR_PIPELINE_MANAGER_20261212
triggers:
  - "pipeline PR"
  - "git pr pipeline manager"
  - "cycle de vie PR"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: branch_name
    description: "Branche feature source de la PR"
  - type: target_branch
    description: "Branche cible (défaut: main)"
  - type: token_source
    description: "Source du token GitHub (keyring)"
outputs:
  - type: pr_number
    description: "Numéro de la PR ouverte sur GitHub"
  - type: pr_url
    description: "URL de la PR ouverte"
  - type: merge_status
    description: "Statut du merge (merged, blocked, failed)"
  - type: proof_dax
    description: "Enregistrements DAX git_proofs (pr-create, pr-review, pr-merge)"
tools:
  - python
  - git
  - requests
governance:
  adr: ADR-GOVERNANCE-GATE
  primitive: git-pr-api-primitive
  primitive: git-dax-proof-primitive
  citizen: git-push-sentinel
  citizen: git-repo-guardian
---
# Skill : Git PR Pipeline Manager

## Description

Gère le cycle de vie complet d'une Pull Request via l'API GitHub directe
(token keyring, pas de gh CLI) : ouverture, inspection des diffs, vérification
mergeable, merge, et enregistrement des preuves DAX à chaque étape.

## When to use

- Ouvrir une PR depuis une branche feature vers `main`.
- Vérifier qu'une PR est mergeable avant de tenter le merge.
- Merger une PR approuvée sans conflit.
- Enregistrer la traçabilité DAX complète (pr-create, pr-review, pr-merge).

## Process

### ÉTAPE-1 — Vérifier dirty state (bloquant, sauf interception-log.txt)

### ÉTAPE-2 — Ouvrir la PR via API GitHub

```python
import requests, keyring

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

### ÉTAPE-3 — Review PR (inspection des diffs)

```python
diff_resp = requests.get(
    f"https://api.github.com/repos/gerivdb/<repo>/pulls/{pr_number}",
    headers=headers
)
pr_detail = diff_resp.json()
files_resp = requests.get(
    f"https://api.github.com/repos/gerivdb/<repo>/pulls/{pr_number}/files",
    headers=headers
)
changed_files = files_resp.json()
# Valider : pr_detail["state"] == "open", pr_detail["mergeable"] is not False
```

### ÉTAPE-4 — Merger la PR via API GitHub

```python
merge_resp = requests.put(
    f"https://api.github.com/repos/gerivdb/<repo>/pulls/{pr_number}/merge",
    headers=headers,
    json={
        "commit_title": f"Merge pull request #{pr_number}",
        "commit_message": "Merge via API GitHub (mode BDCP)",
        "sha": pr_detail["head"]["sha"],
        "merge_method": "merge"
    }
)
merge_resp.raise_for_status()
merge_data = merge_resp.json()
merge_commit_sha = merge_data["sha"]
```

### ÉTAPE-5 — Enregistrer preuves DAX (pr-create, pr-review, pr-merge)

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
python record_git_proof.py --repo <repo> --branch <branch_name> --action pr-create --sha256 <hash> --timestamp-utc $ts --skill git-pr-pipeline-manager --citizen git-push-sentinel --status ok --details '{"pr_number":<N>,"pr_url":"<url>"}'
python record_git_proof.py --repo <repo> --branch <branch_name> --action pr-review --sha256 <hash> --timestamp-utc $ts --skill git-pr-pipeline-manager --citizen git-push-sentinel --status ok --details '{"pr_number":<N>,"review_status":"approved"}'
python record_git_proof.py --repo <repo> --branch main --action pr-merge --sha256 <hash> --timestamp-utc $ts --skill git-pr-pipeline-manager --citizen git-push-sentinel --status ok --details '{"pr_number":<N>,"merge_commit_sha":"<sha>"}'
```

## Usage

```powershell
skill-router.ps1 --skill git-pr-pipeline-manager --repo SKILLS --branch feat/xxx --target-branch main
```

## Anti-patterns

- Utiliser `gh CLI` pour ouvrir ou merger une PR (interdit, mode BDCP).
- Merger une PR sans avoir vérifié qu'elle est ouverte et mergeable.
- Oublier l'enregistrement de preuve DAX à chaque étape du cycle de vie.

## References

- **Primitive** : `L0-CANON\RULES\primitives\git-pr-api-primitive.yaml`
- **Primitive** : `L0-CANON\RULEs\primitives\git-dax-proof-primitive.yaml`
- **Design** : `designs/pr-merge-strategy/`
- **Citizen** : `citizens/git-push-sentinel/validate.py`
- **Citizen** : `citizens/git-repo-guardian/scan.py`
