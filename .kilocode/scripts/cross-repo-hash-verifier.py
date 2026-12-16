#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cross-repo-hash-verifier.py — Vérification hash SHA-256 identique sur RULES/NEXUS/REPO-STANDARDS.

Vérifie que chaque fichier propagé depuis RULES vers NEXUS et REPO-STANDARDS
a le même hash SHA-256 sur les trois répertoires.

Usage :
    python cross-repo-hash-verifier.py [--all]
    python cross-repo-hash-verifier.py <nom_fichier> [<nom_fichier> ...]
"""

import os, hashlib, sys, glob
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
NEXUS_ROOT = r"D:\DO\WEB\TOOLS\L1-INFRA\NEXUS"
REPO_STD_ROOT = r"D:\DO\WEB\TOOLS\REPO-STANDARDS"

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

errors = []
warnings = []
oks = 0

def chk(cond, msg):
    global oks
    if cond:
        oks += 1
        print(f"  [PASS] {msg}")
    else:
        errors.append(msg)
        print(f"  [FAIL] {msg}")

def verify_file(filename, subdir=""):
    """Verify a single file across RULES/NEXUS/REPO-STANDARDS."""
    rules_path = os.path.join(RULES_ROOT, subdir, filename)
    # On NEXUS/REPO-STANDARDS, files are at the top level of .kilo/rules/
    nexus_path = os.path.join(NEXUS_ROOT, ".kilo", "rules", filename)
    repo_std_path = os.path.join(REPO_STD_ROOT, ".kilo", "rules", filename)
    
    fname = os.path.basename(filename)
    print(f"\n  Vérification : {fname}")
    
    # Check RULES (source)
    chk(os.path.exists(rules_path), f"Fichier source existe sur RULES : {fname}")
    if not os.path.exists(rules_path):
        errors.append(f"Source manquant sur RULES : {rules_path}")
        return False
    
    rules_hash = sha256_file(rules_path)
    
    # Check NEXUS
    chk(os.path.exists(nexus_path), f"Fichier existe sur NEXUS : {fname}")
    if os.path.exists(nexus_path):
        nexus_hash = sha256_file(nexus_path)
        chk(rules_hash == nexus_hash, f"Hash SHA-256 identique RULES↔NEXUS : {fname} ({rules_hash[:16]}...)")
        if rules_hash != nexus_hash:
            errors.append(f"Hash mismatch RULES↔NEXUS : {fname}")
    else:
        errors.append(f"Fichier manquant sur NEXUS : {nexus_path}")
    
    # Check REPO-STANDARDS
    chk(os.path.exists(repo_std_path), f"Fichier existe sur REPO-STANDARDS : {fname}")
    if os.path.exists(repo_std_path):
        repo_std_hash = sha256_file(repo_std_path)
        chk(rules_hash == repo_std_hash, f"Hash SHA-256 identique RULES↔REPO-STANDARDS : {fname} ({rules_hash[:16]}...)")
        if rules_hash != repo_std_hash:
            errors.append(f"Hash mismatch RULES↔REPO-STANDARDS : {fname}")
    else:
        errors.append(f"Fichier manquant sur REPO-STANDARDS : {repo_std_path}")
    
    print(f"    Hash RULES   : {rules_hash[:16]}...")
    print(f"    Hash NEXUS   : {'OK' if os.path.exists(nexus_path) and sha256_file(nexus_path) == rules_hash else 'MANQUANT/DIFFERENT'}")
    print(f"    Hash REPO-STD: {'OK' if os.path.exists(repo_std_path) and sha256_file(repo_std_path) == rules_hash else 'MANQUANT/DIFFERENT'}")
    
    return len([e for e in errors if fname in e]) == 0

def main():
    if len(sys.argv) < 2:
        print("Usage: python cross-repo-hash-verifier.py <nom_fichier> [<nom_fichier> ...]")
        print("       python cross-repo-hash-verifier.py --all")
        sys.exit(1)
    
    files = []
    if sys.argv[1] == "--all":
        # Collect all propagated files
        rules_dir = os.path.join(RULES_ROOT, ".kilocode", "rules")
        adr_dir = os.path.join(RULES_ROOT, "ADR")
        nodes_dir = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "nodes")
        branches_dir = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "branches")
        
        # Rules (.md) in .kilocode/rules/
        for f in sorted(glob.glob(os.path.join(rules_dir, "*.md"))):
            files.append((os.path.basename(f), ".kilocode/rules/"))
        
        # ADRs (.md) in ADR/
        for f in sorted(glob.glob(os.path.join(adr_dir, "*.md"))):
            files.append((os.path.basename(f), "ADR/"))
        
        # M3 nodes (.yaml) - propagated to .kilo/rules/ on NEXUS/REPO-STANDARDS
        for f in sorted(glob.glob(os.path.join(nodes_dir, "*.yaml"))):
            files.append((os.path.basename(f), ".kilocode/regulation/m3-tree/nodes/"))
        
        # M3 branches (.yaml) - propagated to .kilo/rules/ on NEXUS/REPO-STANDARDS
        for f in sorted(glob.glob(os.path.join(branches_dir, "*.yaml"))):
            files.append((os.path.basename(f), ".kilocode/regulation/m3-tree/branches/"))
    else:
        # Files specified without subdir - check in .kilo/rules/ on NEXUS/REPO-STANDARDS
        for f in sys.argv[1:]:
            files.append((f, ""))
    
    if not files:
        print("[INFO] Aucun fichier à vérifier")
        sys.exit(0)
    
    print(f"=== CROSS-REPO HASH VERIFICATION ===")
    print(f"  Fichiers à vérifier : {len(files)}")
    print()
    
    all_ok = True
    for fname, subdir in files:
        if not verify_file(fname, subdir):
            all_ok = False
    
    print(f"\n=== RÉSUMÉ ===")
    print(f"  Fichiers vérifiés : {len(files)}")
    print(f"  Vérifications passées : {oks}")
    print(f"  Erreurs : {len(errors)}")
    print(f"  Avertissements : {len(warnings)}")
    
    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print(f"    - {e}")
        sys.exit(1)
    
    if warnings:
        print("\n  AVERTISSEMENTS :")
        for w in warnings:
            print(f"    - {w}")
    
    if all_ok and len(errors) == 0:
        print("\n✅ TOUS LES FICHIERS SONT COHÉRENTS SUR RULES/NEXUS/REPO-STANDARDS")
    else:
        print(f"\n❌ {len(errors)} ERREUR(S) DÉTECTÉE(S)")

if __name__ == "__main__":
    main()
