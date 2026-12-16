#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
propagate-ontology-design.py — Propagation des fichiers ONTOLOGY concepts vers NEXUS/REPO-STANDARDS.

Usage :
    python propagate-ontology-design.py
"""

import os, hashlib, shutil, sys
from datetime import datetime, timezone

ONTOLOGY_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY"
NEXUS_RULES = r"D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo\rules"
REPO_STD_RULES = r"D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo\rules"

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

ONTOLOGY_FILES = [
    "concepts/meta.md",
    "concepts/metapoetique.md",
    "concepts/auto-poetique.md",
    "concepts/dax.md",
    "concepts/meta-concept.md",
    "concepts/aufhebung.md",
    "concepts/elevation-abstraction.md",
    "concepts/audit.md",
    "concepts/verification.md",
    "concepts/evaluation.md",
]

errors = []
oks = 0

def chk(cond, msg):
    global oks
    if cond:
        oks += 1
        print("  [PASS] " + msg)
    else:
        errors.append(msg)
        print("  [FAIL] " + msg)

def main():
    now = utc_now()
    
    for rel_path in ONTOLOGY_FILES:
        src_path = os.path.join(ONTOLOGY_ROOT, rel_path)
        fname = os.path.basename(rel_path)
        dst_name = "ontology__" + rel_path.replace("/", "__").replace("\\", "__")
        
        if not os.path.exists(src_path):
            errors.append("Fichier manquant sur disque : " + rel_path)
            print("  [FAIL] " + rel_path + " : fichier introuvable")
            continue
        
        file_hash = sha256_file(src_path)
        
        for dst_dir in [NEXUS_RULES, REPO_STD_RULES]:
            dst_path = os.path.join(dst_dir, dst_name)
            try:
                shutil.copy2(src_path, dst_path)
                dst_hash = sha256_file(dst_path)
                if file_hash == dst_hash:
                    chk(True, rel_path + " → " + os.path.basename(dst_dir) + "/" + dst_name + " (hash=" + file_hash[:16] + "...)")
                else:
                    errors.append("Hash mismatch after copy: " + rel_path + " → " + dst_dir)
                    print("  [FAIL] Hash mismatch: " + rel_path + " → " + dst_dir)
            except Exception as e:
                errors.append("Copy error: " + rel_path + " → " + dst_dir + ": " + str(e))
                print("  [ERROR] " + rel_path + " → " + dst_dir + ": " + str(e))
        
        print("  [OK] " + rel_path + " : propagé vers NEXUS + REPO-STANDARDS")
    
    print("\n=== RÉSUMÉ ===")
    print("  Fichiers traités : " + str(len(ONTOLOGY_FILES)))
    print("  Vérifications passées : " + str(oks))
    print("  Erreurs : " + str(len(errors)))
    
    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print("    - " + e)
        sys.exit(1)
    
    print("\n✅ TOUS LES FICHIERS ONTOLOGY SONT PROPAGÉS AVEC HASH VÉRIFIÉ")

if __name__ == "__main__":
    main()
