---
name: git-pr-merger
description: >
  Merger une PR sur `main` via API GitHub (PUT /merges), vérifier le résultat,
  et enregistrer la preuve DAX.
version: "1.0.0"
status: active
layer: L0
intent_hash: 0xSKILL_GIT_PR_MERGER_20261211
triggers:
  - "merge PR"
  - "merger pull request"
  - "git-pr-merger"
inputs:
  - type: repo_path
    description: "Chemin absolu du dépôt git cible"
  - type: pr_number
    description: "Numéro de la PR à merger sur GitHub"
  - type: target_branch
    description: "Branche cible (défaut: main)"
  - type: token_source
    description: "Source du token GitHub (keyring)"
outputs:
  - type: merge_commit_sha
    description: "SHA du commit de merge sur main"
  - type: merge_status
    description: "Statut du merge (merged, blocked, failed)"
  - type: proof_dax
    description: "Enregistrement DAX git_proofs (action=pr-merge)"
tools:
  - python
  - git
  - requests
governance:
  adr: ADR-GOVERNANCE-GATE
  design: pr-merge-strategy
  design: git-push-orchestrator
  citizen: git-push-sentinel
  citizen: git-repo-guardian
---
# Skill : Git PR Merger

## Description

Merger une Pull Request sur `main` via l'API GitHub directe (`PUT /repos/gerivdb/SKILLS/pulls/<N>/merge`), vérifier le résultat du merge, et enregistrer la preuve DAX.

## When to use

- Une fois la PR reviewée et approuvée.
- Pour intégrer la branche feature sur `main` sans push direct.
- Après merge, vérifier que `main` est à jour et enregistrer la preuve DAX.

## Process

### ÉTAPE-1 — Vérifier que la PR est approuvée et sans conflit

```python
import requests, keyring

token = keyring.get_password("gh:github.com", "user")
headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}
pr_resp = requests.get(
    f"https://api.github.com/repos/gerivdb/SKILLS/pulls/{pr_number}",
    headers=headers
)
pr = pr_resp.json()
if pr["state"] != "open":
    raise SystemExit(f"PR #{pr_number} n'est pas ouverte (état: {pr['state']})")
if pr.get("mergeable") is False:
    raise SystemExit(f"PR #{pr_number} a des conflits non résolus")
```

### ÉTAPE-2 — Merger la PR via API GitHub

```python
merge_resp = requests.put(
    f"https://api.github.com/repos/gerivdb/SKILLS/pulls/{pr_number}/merge",
    headers=headers,
    json={
        "commit_title": f"Merge pull request #{pr_number}",
        "commit_message": "Merge via API GitHub (mode BDCP)",
        "sha": pr["head"]["sha"],
        "merge_method": "merge"
    }
)
merge_resp.raise_for_status()
merge_data = merge_resp.json()
merge_commit_sha = merge_data["sha"]
merge_status = merge_data["merged"]
```

### ÉTAPE-3 — Vérifier le résultat sur main

```powershell
git checkout main
git pull origin main
git log --oneline main | Select-Object -First 5
```

### ÉTAPE-4 — Enregistrer preuve DAX (pr-merge)

```powershell
$ts = (Get-Date).ToUniversalTime().ToString("o")
$hash = <SHA-256 du SHA de commit de merge + diff>
python D:\DO\WEB\TOOLS\L1-INFRA\DAX\scripts\record_git_proof.py --repo SKILLS --branch main --action pr-merge --sha256 $hash --timestamp-utc $ts --skill git-pr-merger --citizen git-push-sentinel --status ok --details '{"pr_number":<N>,"merge_commit_sha":"<sha>"}'
```

## Usage

```powershell
# Via le skill router
skill-router.ps1 --skill git-pr-merger --repo SKILLS --pr-number <N> --target-branch main
```

## Anti-patterns

- Merger une PR sans avoir vérifié qu'elle est approuvée et sans conflit.
- Pousser directement sur `main` au lieu de merger via la PR.
- Merger une PR avec des conflits non résolus.
- Oublier l'enregistrement de preuve DAX après merge.

## References

- **Design** : `designs/pr-merge-strategy/`
- **Design** : `designs/git-push-orchestrator/`
- **Citizen** : `citizens/git-push-sentinel/validate.py`
- **Citizen** : `citizens/git-repo-guardian/scan.py`
