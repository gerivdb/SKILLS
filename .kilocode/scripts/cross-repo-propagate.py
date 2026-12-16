#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cross-repo-propagate.py — Propagation complète des fichiers RULES → NEXUS/REPO-STANDARDS.

Copie tous les fichiers gérés (règles, ADR, nœuds M3, branches M3) depuis RULES
vers NEXUS et REPO-STANDARDS avec vérification hash SHA-256 à chaque étape.

Usage :
    python cross-repo-propagate.py --all
"""

import os, hashlib, shutil, sys, glob, sqlite3
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
NEXUS_RULES = r"D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo\rules"
REPO_STD_RULES = r"D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo\rules"

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

errors = []
oks = 0

def chk(cond, msg):
    global oks
    if cond:
        oks += 1
        print(f"  [PASS] {msg}")
    else:
        errors.append(msg)
        print(f"  [FAIL] {msg}")

def propagate_file(src_path, fname):
    """Propagate a single file to NEXUS and REPO-STANDARDS with hash verification."""
    global oks
    src_hash = sha256_file(src_path)
    
    for dst_dir in [NEXUS_RULES, REPO_STD_RULES]:
        dst_path = os.path.join(dst_dir, fname)
        try:
            shutil.copy2(src_path, dst_path)
            dst_hash = sha256_file(dst_path)
            if src_hash == dst_hash:
                oks += 1
                print(f"  [OK] {fname} → {os.path.basename(dst_dir)} (hash={src_hash[:16]}...)")
            else:
                errors.append(f"Hash mismatch after copy: {fname} → {dst_dir}")
                print(f"  [FAIL] Hash mismatch: {fname} → {dst_dir}")
        except Exception as e:
            errors.append(f"Copy error: {fname} → {dst_dir}: {e}")
            print(f"  [ERROR] {fname} → {dst_dir}: {e}")
    
    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()
    now = utc_now()
    
    # Record git_proofs
    for repo in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
        cur.execute(
            "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
            (repo, "main", "cross_repo_propagation", src_hash, now, "rules-lifecycle", "rules-citizen", "ok", fname)
        )
    
    conn.commit()
    conn.close()

def main():
    if len(sys.argv) < 2 or sys.argv[1] != "--all":
        print("Usage: python cross-repo-propagate.py --all")
        sys.exit(1)
    
    global DAX_DB
    DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
    
    # Collect all files to propagate
    rules_dir = os.path.join(RULES_ROOT, ".kilocode", "rules")
    adr_dir = os.path.join(RULES_ROOT, "ADR")
    nodes_dir = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "nodes")
    branches_dir = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "branches")
    
    all_files = []
    for f in sorted(glob.glob(os.path.join(rules_dir, "*.md"))):
        all_files.append((os.path.join(rules_dir, f), os.path.basename(f)))
    for f in sorted(glob.glob(os.path.join(adr_dir, "*.md"))):
        all_files.append((os.path.join(adr_dir, f), os.path.basename(f)))
    for f in sorted(glob.glob(os.path.join(nodes_dir, "*.yaml"))):
        all_files.append((os.path.join(nodes_dir, f), os.path.basename(f)))
    for f in sorted(glob.glob(os.path.join(branches_dir, "*.yaml"))):
        all_files.append((os.path.join(branches_dir, f), os.path.basename(f)))
    
    print(f"=== CROSS-REPO PROPAGATION ===")
    print(f"  Fichiers à propager : {len(all_files)}")
    print()
    
    for src_path, fname in all_files:
        propagate_file(src_path, fname)
    
    print(f"\n=== RÉSUMÉ ===")
    print(f"  Fichiers propagés : {len(all_files)}")
    print(f"  Vérifications passées : {oks}")
    print(f"  Erreurs : {len(errors)}")
    
    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print(f"    - {e}")
        sys.exit(1)
    
    print("\n✅ TOUS LES FICHIERS SONT PROPAGÉS AVEC HASH VÉRIFIÉ")

if __name__ == "__main__":
    main()
