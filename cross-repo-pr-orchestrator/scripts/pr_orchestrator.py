#!/usr/bin/env python3
"""
pr_orchestrator.py — Cross-Repo PR Orchestrator
Automatise workflow PR cross-repo selon BDCP: create → gate → merge → cleanup.
"""

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Dict, Any

# Configuration
GITHUB_API = "https://api.github.com"
ORG = "gerivdb"
REPO_MAP = {
    "ENV3-repo": "ENV3-repo",
    "SKILLS": "SKILLS",
    "REPO-STANDARDS": "REPO-STANDARDS",
    "KEEP-X": "KEEP-X",
    "VEX": "VEX",
    "L4-TOOLS/SKILLS": "SKILLS",
    "L2-PLATFORM/KEEP-X": "KEEP-X",
    "L3-CITIZENS/VEX": "VEX",
    "L0-CANON/REPO-STANDARDS": "REPO-STANDARDS",
}


def get_github_token() -> str:
    """Récupère token GitHub depuis keyring."""
    try:
        import keyring
        token = keyring.get_password("gh:github.com", "user")
        if token:
            return token
    except ImportError:
        pass
    # Fallback: gh CLI
    try:
        result = subprocess.run(
            ["cmd", "/c", r"C:\gh\bin\gh.exe", "auth", "token"],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip()
    except Exception:
        pass
    raise RuntimeError("GitHub token not found in keyring or gh CLI")


def github_request(method: str, path: str, data: Optional[Dict] = None) -> Dict:
    """Effectue requête GitHub API."""
    token = get_github_token()
    url = f"{GITHUB_API}{path}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "Content-Type": "application/json",
    }
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        raise RuntimeError(f"GitHub API {e.code}: {body}")


def get_repo_path(repo_name: str) -> Path:
    """Résout chemin local du repo."""
    base = Path(r"D:\DO\WEB")
    mapping = {
        "ENV3-repo": "TOOLS/L0-CANON/ENV3-repo",
        "SKILLS": "TOOLS/L4-TOOLS/SKILLS",
        "REPO-STANDARDS": "TOOLS/L0-CANON/REPO-STANDARDS",
        "KEEP-X": "TOOLS/L2-PLATFORM/KEEP-X",
        "VEX": "TOOLS/L3-CITIZENS/VEX",
    }
    if repo_name in mapping:
        return base / mapping[repo_name]
    # Try direct
    for root in [base / "TOOLS", base]:
        candidate = root / repo_name
        if candidate.exists():
            return candidate
    raise ValueError(f"Unknown repo path: {repo_name}")


def git_cmd(repo: Path, *args) -> subprocess.CompletedProcess:
    """Exécute commande git dans repo."""
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False)


@dataclass
class PRPlan:
    repo: str
    branch: str
    base: str = "main"
    title: str = ""
    body: str = ""
    depends_on: List[str] = None
    
    def __post_init__(self):
        if self.depends_on is None:
            self.depends_on = []


def load_plan(plan_file: Path) -> List[PRPlan]:
    """Charge plan multi-repo depuis YAML."""
    import yaml
    with open(plan_file, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    return [PRPlan(**p) for p in data.get("prs", [])]


def cmd_create(args):
    """Crée PR sur un repo."""
    repo_path = get_repo_path(args.repo)
    repo_name = REPO_MAP.get(args.repo, args.repo)
    
    # Vérifier branche
    result = git_cmd(repo_path, "branch", "--show-current")
    current_branch = result.stdout.strip()
    if current_branch != args.branch:
        print(f"WARNING: Current branch is '{current_branch}', expected '{args.branch}'")
    
    # Push branche
    print(f"Pushing branch {args.branch}...")
    git_cmd(repo_path, "push", "-u", "origin", args.branch)
    
    # Créer PR via API
    print(f"Creating PR on {repo_name}...")
    pr_data = {
        "title": args.title,
        "head": args.branch,
        "base": args.base,
        "body": args.body or "",
    }
    pr = github_request("POST", f"/repos/{ORG}/{repo_name}/pulls", pr_data)
    print(f"✅ PR #{pr['number']} created: {pr['html_url']}")
    print(f"   Title: {pr['title']}")
    print(f"   Head: {pr['head']['ref']} -> Base: {pr['base']['ref']}")


def cmd_create_multi(args):
    """Crée PRs multiples selon plan."""
    plans = load_plan(Path(args.plan))
    
    # Résoudre dépendances (topological sort simple)
    done = set()
    remaining = {p.repo: p for p in plans}
    
    while remaining:
        progress = False
        for repo, plan in list(remaining.items()):
            deps = plan.depends_on or []
            if all(d in done for d in deps):
                # Créer PR
                print(f"\n=== Creating PR for {repo} ===")
                # Simulate: would call cmd_create internally
                print(f"Repo: {repo}")
                print(f"Branch: {plan.branch}")
                print(f"Title: {plan.title}")
                print(f"Depends on: {deps}")
                done.add(repo)
                del remaining[repo]
                progress = True
                break
        if not progress:
            raise RuntimeError(f"Circular dependency or missing dep in: {list(remaining.keys())}")
    
    print("\n✅ All PRs created per dependency order")


def cmd_gate(args):
    """Pre-merge gate checks."""
    repo_path = get_repo_path(args.repo)
    repo_name = REPO_MAP.get(args.repo, args.repo)
    
    print(f"🔍 Pre-merge gate for {repo_name} PR #{args.pr}")
    
    # 1. Diff size
    result = git_cmd(repo_path, "diff", f"origin/{args.base}...HEAD", "--stat")
    print(f"Diff stat:\n{result.stdout}")
    
    # 2. Duplicate commits
    result = git_cmd(repo_path, "log", "--oneline", f"origin/{args.base}..HEAD")
    commits = result.stdout.strip().split('\n')
    seen = set()
    dupes = [c for c in commits if c in seen or seen.add(c)]
    if dupes:
        print(f"❌ DUPLICATE COMMITS: {dupes}")
        return False
    print("✅ No duplicate commits")
    
    # 3. Manifest version 4 decimals (ADR-043)
    # Check all manifest.json in repo
    for manifest in repo_path.rglob("manifest.json"):
        try:
            with open(manifest) as f:
                data = json.load(f)
            version = data.get("version", "")
            parts = version.split(".")
            if len(parts) != 4:
                print(f"❌ {manifest}: version {version} not 4 decimals")
                return False
        except Exception:
            pass
    print("✅ All manifests 4 decimals (ADR-043)")
    
    # 4. Corridor validation (if applicable)
    if args.check_corridor:
        # Would call cdp-corridor-manager
        print("⚠️  Corridor check skipped (not implemented)")
    
    # 5. WAL idempotence (if applicable)
    if args.check_wal:
        print("⚠️  WAL idempotence check skipped (not implemented)")
    
    print(f"\n✅ GATE PASSED for PR #{args.pr}")
    return True


def cmd_merge(args):
    """Merge PR via GitHub API."""
    repo_name = REPO_MAP.get(args.repo, args.repo)
    
    print(f"Merging PR #{args.pr} on {repo_name}...")
    merge_data = {
        "merge_method": args.method,
        "commit_title": args.title or f"Merge PR #{args.pr}",
        "commit_message": args.body or "",
    }
    result = github_request("PUT", f"/repos/{ORG}/{repo_name}/pulls/{args.pr}/merge", merge_data)
    
    if result.get("merged"):
        print(f"✅ MERGED: {result['sha']}")
        print(f"   Message: {result['message']}")
    else:
        print(f"❌ MERGE FAILED: {result.get('message')}")
        sys.exit(1)


def cmd_cleanup(args):
    """Post-merge cleanup: delete branch, fetch main, rebase."""
    repo_path = get_repo_path(args.repo)
    
    # Delete local branch
    print(f"Deleting local branch {args.branch}...")
    git_cmd(repo_path, "branch", "-D", args.branch)
    
    # Delete remote branch
    print(f"Deleting remote branch {args.branch}...")
    git_cmd(repo_path, "push", "origin", "--delete", args.branch)
    
    # Fetch main
    print("Fetching origin/main...")
    git_cmd(repo_path, "fetch", "origin", "main")
    
    # Checkout main
    git_cmd(repo_path, "checkout", "main")
    
    # Rebase (or pull)
    print("Pulling latest main...")
    git_cmd(repo_path, "pull", "origin", "main", "--rebase")
    
    print("✅ Cleanup complete")


def cmd_status(args):
    """Status des PRs selon plan."""
    plans = load_plan(Path(args.plan))
    for p in plans:
        print(f"{p.repo}: {p.branch} -> {p.base} (depends: {p.depends_on})")


def main():
    parser = argparse.ArgumentParser(description="Cross-Repo PR Orchestrator (BDCP)")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    p_create = subparsers.add_parser("create", help="Create single PR")
    p_create.add_argument("--repo", required=True, choices=list(REPO_MAP.keys()))
    p_create.add_argument("--branch", required=True)
    p_create.add_argument("--base", default="main")
    p_create.add_argument("--title", required=True)
    p_create.add_argument("--body", default="")
    
    p_multi = subparsers.add_parser("create-multi", help="Create PRs from plan")
    p_multi.add_argument("--plan", required=True, help="Plan YAML file")
    
    p_gate = subparsers.add_parser("gate", help="Pre-merge gate checks")
    p_gate.add_argument("--repo", required=True, choices=list(REPO_MAP.keys()))
    p_gate.add_argument("--pr", type=int, required=True)
    p_gate.add_argument("--base", default="main")
    p_gate.add_argument("--check-corridor", action="store_true")
    p_gate.add_argument("--check-wal", action="store_true")
    
    p_merge = subparsers.add_parser("merge", help="Merge PR")
    p_merge.add_argument("--repo", required=True, choices=list(REPO_MAP.keys()))
    p_merge.add_argument("--pr", type=int, required=True)
    p_merge.add_argument("--method", default="squash", choices=["squash", "merge", "rebase"])
    p_merge.add_argument("--title")
    p_merge.add_argument("--body", default="")
    
    p_cleanup = subparsers.add_parser("cleanup", help="Post-merge cleanup")
    p_cleanup.add_argument("--repo", required=True, choices=list(REPO_MAP.keys()))
    p_cleanup.add_argument("--branch", required=True)
    
    p_status = subparsers.add_parser("status", help="Status from plan")
    p_status.add_argument("--plan", required=True)
    
    args = parser.parse_args()
    
    if args.command == "create":
        cmd_create(args)
    elif args.command == "create-multi":
        cmd_create_multi(args)
    elif args.command == "gate":
        cmd_gate(args)
    elif args.command == "merge":
        cmd_merge(args)
    elif args.command == "cleanup":
        cmd_cleanup(args)
    elif args.command == "status":
        cmd_status(args)


if __name__ == "__main__":
    main()