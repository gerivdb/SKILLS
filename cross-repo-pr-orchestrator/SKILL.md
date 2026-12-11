---
type: SKILL
version: "1.0.0"
intent_hash: 0xSKILL_CROSS_REPO_PR_ORCHESTRATOR_20261201
status: active
name: cross-repo-pr-orchestrator
description: "Orchestrateur de PR cross-repo. Automatise création, validation, merge de PRs sur multiples dépôts. Intègre ECOS-CLI, KIVA-CLI, GitHub API (via keyring), bdcp-kiva-workflow. Gère dépendances inter-repo, checks pre-merge, cleanup post-merge."
location: "D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\cross-repo-pr-orchestrator\scripts\pr_orchestrator.py"
untracked: false
---

# SKILL — Cross-Repo PR Orchestrator

## Objectif

Industrialise le workflow **PR cross-repo** selon `bdcp-kiva-workflow` : création branche feature → commit atomique → push → PR via GitHub API (keyring) → pre-merge gate → merge → cleanup. Gère les dépendances inter-repo et le nettoyage post-merge.

## Workflow standardisé (BDCP)

```
1. BRANCHE : feat/<jurisdiction>-<slug>-<id> depuis main
2. COMMIT  : Atomique (max 3 fichiers, <30min) — message Conventional Commits
3. PUSH    : git push -u origin <branch>
4. PR      : POST /repos/<owner>/<repo>/pulls (GitHub API, keyring token)
5. GATE    : pre-merge (ext-code-reviewer) — diff, doublons, tests
6. MERGE   : PUT /repos/<owner>/<repo>/pulls/<n>/merge (squash)
7. CLEANUP : delete branch local + remote, fetch main, rebase
```

## Dépendances cross-repo

| Type | Gestion |
|------|---------|
| **Séquentielle** | PR repo A → merge → PR repo B (dépend de A) |
| **Parallèle** | PRs indépendants lancés simultanément |
| **Monorepo split** | Un commit → PRs multiples (via ECOS-CLI sync) |

## CLI

```bash
# Créer PR sur repo unique
python scripts/pr_orchestrator.py create \
  --repo ENV3-repo \
  --branch feat/keep-clawx-harmonization-001 \
  --title "feat(keep): Add Keep support to CLAW-X" \
  --body "Adds content_keep.js, corridor #clawx-keep-kilo1..."

# Créer PRs cross-repo (dépendants)
python scripts/pr_orchestrator.py create-multi \
  --plan pr_plan.yaml

# Pre-merge gate
python scripts/pr_orchestrator.py gate --pr 27 --repo ENV3-repo

# Merge PR
python scripts/pr_orchestrator.py merge --pr 27 --repo ENV3-repo --method squash

# Post-merge cleanup
python scripts/pr_orchestrator.py cleanup --repo ENV3-repo --branch feat/...

# Status multi-repo
python scripts/pr_orchestrator.py status --plan pr_plan.yaml
```

## Plan multi-repo (YAML)

```yaml
# pr_plan.yaml
prs:
  - repo: ENV3-repo
    branch: feat/keep-clawx-harmonization-001
    base: main
    title: "feat(keep): Add Keep support to CLAW-X"
    depends_on: []  # pas de dépendance
    
  - repo: SKILLS
    branch: feat/dax-skills-registration
    base: main
    title: "feat(skills): Add Keep harmonization skills"
    depends_on: ["ENV3-repo"]  # attend merge ENV3-repo
    
  - repo: L2-PLATFORM/KEEP-X
    branch: feat/wal-idempotent
    base: main
    title: "feat(core): ThreadedHTTPServer + INSERT OR IGNORE"
    depends_on: ["SKILLS"]
```

## Pre-merge Gate (ext-code-reviewer)

```python
# Checks automatiques
checks = [
    "diff_main_vs_branch < 500 lines",
    "no_duplicate_commits (git log --oneline | sort | uniq -d)",
    "tests_pass (pytest, cargo test, zig build test)",
    "lint_pass (ruff, zig fmt --check)",
    "manifest_version_4_decimals (ADR-043)",
    "corridor_valid (cdp-corridor-manager verify)",
    "wal_idempotent (wal-0x243-sync test-idempotence)",
]
```

## GitHub API via Keyring (BDCP)

```python
# Token depuis keyring (pas gh CLI)
token = keyring.get_password("gh:github.com", "user")
headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}

# Create PR
POST https://api.github.com/repos/gerivdb/{repo}/pulls
{ "title": "...", "head": "branch", "base": "main", "body": "..." }

# Merge PR
PUT https://api.github.com/repos/gerivdb/{repo}/pulls/{n}/merge
{ "merge_method": "squash", "commit_title": "...", "commit_message": "..." }
```

## IntentHash

**0xSKILL_CROSS_REPO_PR_ORCHESTRATOR_20261201**

## ADR de référence

- **bdcp-kiva-workflow** (workflow BDCP obligatoire)
- **ADR-2026-07-28-018-EMERGENCY-ROLLBACK-PIPELINE** (rollback)
- **ADR-2026-07-28-019-INTENT-VALIDATION-PIPELINE** (validation)
- **ADR-2026-07-28-020-CTULU-TRIX-ECOS-CLI-ORCHESTRATION** (orchestration)
- **ecos-cli-launcher-multirepo** (patterns cross-repo)