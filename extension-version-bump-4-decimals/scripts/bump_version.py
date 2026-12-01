#!/usr/bin/env python3
"""
bump_version.py — Extension version bump 4 decimals (ADR-043)
Automatise le bump MAJOR.MINOR.PATCH.BUILD pour extensions Chromium MV3.
"""

import argparse
import json
import subprocess
import sys
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple, Dict, Optional

# Configuration
SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = SKILL_DIR / "extensions.yaml"
ADR_REF = "ADR-043-EXTENSION-VERSIONING-4-DECIMALS"
INTENT_HASH = "0xADR_043_EXTENSION_VERSIONING_4_DECIMALS_20261201"

# ADR fields required in manifest.json
REQUIRED_ADR_FIELDS = {
    "_adr": ADR_REF,
    "_intent_hash": INTENT_HASH
}

# Valid bump levels
VALID_LEVELS = ["major", "minor", "patch", "build"]

def load_config() -> Dict:
    """Load extensions configuration from YAML."""
    import yaml
    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def parse_version(version: str) -> Tuple[int, int, int, int]:
    """Parse version string MAJOR.MINOR.PATCH.BUILD."""
    parts = version.split('.')
    if len(parts) != 4:
        raise ValueError(f"Version must have 4 decimals: {version}")
    return tuple(int(p) for p in parts)

def compute_new_version(current: str, level: str) -> str:
    """Compute new version based on bump level."""
    major, minor, patch, build = parse_version(current)
    
    if level == "major":
        return f"{major + 1}.0.0.0"
    elif level == "minor":
        return f"{major}.{minor + 1}.0.0"
    elif level == "patch":
        return f"{major}.{minor}.{patch + 1}.0"
    elif level == "build":
        return f"{major}.{minor}.{patch}.{build + 1}"
    else:
        raise ValueError(f"Invalid level: {level}. Must be one of {VALID_LEVELS}")

def read_manifest(ext_path: Path) -> Dict:
    """Read manifest.json with preserved key order."""
    manifest_file = ext_path / "manifest.json"
    if not manifest_file.exists():
        raise FileNotFoundError(f"manifest.json not found: {manifest_file}")
    with open(manifest_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def validate_manifest(manifest: Dict) -> Tuple[bool, str]:
    """Validate manifest has required ADR fields and 4-decimal version."""
    version = manifest.get("version", "")
    try:
        parse_version(version)
    except ValueError as e:
        return False, f"Invalid version format: {e}"
    
    for field, expected in REQUIRED_ADR_FIELDS.items():
        actual = manifest.get(field)
        if actual != expected:
            return False, f"Missing or incorrect {field}: expected '{expected}', got '{actual}'"
    
    # Check host_permissions match content_scripts targets
    content_matches = set()
    for cs in manifest.get("content_scripts", []):
        content_matches.update(cs.get("matches", []))
    
    host_perms = set(manifest.get("host_permissions", []))
    for match in content_matches:
        # Convert match pattern to host permission
        if match.startswith("https://"):
            domain = match.split('/')[2] + "/*"
            if domain not in host_perms and "*" not in host_perms:
                return False, f"host_permissions missing for content_script match: {match}"
    
    return True, "OK"

def update_manifest(ext_path: Path, new_version: str) -> Dict:
    """Update manifest.json with new version, preserving structure."""
    manifest = read_manifest(ext_path)
    manifest["version"] = new_version
    manifest["_adr"] = ADR_REF
    manifest["_intent_hash"] = INTENT_HASH
    
    manifest_file = ext_path / "manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write('\n')  # trailing newline
    
    return manifest

def sha256_file(path: Path) -> str:
    """Compute SHA-256 of file."""
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()

def git_add_commit(ext_path: Path, repo_root: Path, new_version: str, level: str, reason: str) -> str:
    """Stage and commit manifest.json with standardized message."""
    manifest_rel = ext_path.relative_to(repo_root) / "manifest.json"
    
    # Stage
    subprocess.run(["git", "add", str(manifest_rel)], cwd=repo_root, check=True)
    
    # Commit message
    msg = (
        f"chore({ext_path.name}): bump to v{new_version} ({level.upper()}) — {reason}\n\n"
        f"ADR: {ADR_REF}\n"
        f"IntentHash: {INTENT_HASH}\n"
        f"Level: {level}"
    )
    
    result = subprocess.run(
        ["git", "commit", "-m", msg],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True
    )
    
    # Get commit SHA
    sha = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True
    ).stdout.strip()
    
    return sha

def main():
    parser = argparse.ArgumentParser(description="Extension version bump 4 decimals (ADR-043)")
    parser.add_argument("--extension", required=True, help="Extension name (from config)")
    parser.add_argument("--level", choices=VALID_LEVELS, default="build", help="Bump level")
    parser.add_argument("--reason", default="Micro-modification non-régression", help="Reason for bump")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without writing")
    parser.add_argument("--no-commit", action="store_true", help="Update manifest but don't commit")
    
    args = parser.parse_args()
    
    # Load config
    config = load_config()
    extensions = config.get("extensions", {})
    
    if args.extension not in extensions:
        print(f"ERROR: Unknown extension '{args.extension}'. Available: {list(extensions.keys())}")
        sys.exit(1)
    
    ext_cfg = extensions[args.extension]
    ext_path = Path(ext_cfg["path"])
    repo_root = Path(ext_cfg.get("repo_root", ext_path.parent))
    
    if not ext_path.exists():
        print(f"ERROR: Extension path not found: {ext_path}")
        sys.exit(1)
    
    # Read current manifest
    manifest = read_manifest(ext_path)
    current_version = manifest.get("version", "0.0.0.0")
    new_version = compute_new_version(current_version, args.level)
    
    print(f"Extension: {args.extension}")
    print(f"Current version: {current_version}")
    print(f"New version: {new_version} ({args.level.upper()})")
    print(f"Reason: {args.reason}")
    print(f"Path: {ext_path}")
    
    if args.dry_run:
        print("\n[DRY-RUN] No changes made")
        return
    
    # Update manifest
    updated = update_manifest(ext_path, new_version)
    
    # Validate
    ok, msg = validate_manifest(updated)
    if not ok:
        print(f"ERROR: Manifest validation failed: {msg}")
        sys.exit(1)
    
    print(f"Manifest updated and validated: {msg}")
    
    # SHA-256 proof
    manifest_file = ext_path / "manifest.json"
    file_hash = sha256_file(manifest_file)
    print(f"SHA-256: {file_hash}")
    print(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    
    if args.no_commit:
        print("Skipping commit (--no-commit)")
        return
    
    # Commit
    commit_sha = git_add_commit(ext_path, repo_root, new_version, args.level, args.reason)
    print(f"Committed: {commit_sha}")
    
    # Final proof
    print(f"\n✅ BUMP COMPLETE")
    print(f"Extension: {args.extension}")
    print(f"Version: {current_version} → {new_version}")
    print(f"Level: {args.level}")
    print(f"Commit: {commit_sha}")
    print(f"Manifest SHA-256: {file_hash}")
    print(f"ADR: {ADR_REF}")
    print(f"IntentHash: {INTENT_HASH}")

if __name__ == "__main__":
    main()