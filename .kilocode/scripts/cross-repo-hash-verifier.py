#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cross-repo-hash-verifier.py — Vérification hash SHA-256 identique sur RULES/NEXUS/REPO-STANDARDS.

Vérifie que chaque fichier propagé depuis RULES et unified-design vers NEXUS et REPO-STANDARDS
a le même hash SHA-256 sur les trois répertoires.

Usage :
    python cross-repo-hash-verifier.py [--all]
"""

import os, hashlib, sys, glob
from datetime import datetime, timezone

RULES_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\RULES"
UD_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\unified-design"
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

errors = []
warnings = []
oks = 0

def chk(cond, msg):
    global oks
    if cond:
        oks += 1
        print("  [PASS] " + msg)
    else:
        errors.append(msg)
        print("  [FAIL] " + msg)

def unique_dst_name(rel_path):
    return rel_path.replace("/", "__").replace("\\", "__")

def verify_file(src_path, rel_path, dst_name):
    """Verify a single file across source/NEXUS/REPO-STANDARDS."""
    fname = os.path.basename(rel_path)
    print("  Vérification : " + rel_path)
    
    # Source
    chk(os.path.exists(src_path), "Fichier source existe : " + rel_path)
    if not os.path.exists(src_path):
        errors.append("Source manquant : " + src_path)
        return False
    
    src_hash = sha256_file(src_path)
    
    # NEXUS
    dst_n = os.path.join(NEXUS_RULES, dst_name)
    chk(os.path.exists(dst_n), "Fichier existe sur NEXUS : " + dst_name)
    if os.path.exists(dst_n):
        dst_n_hash = sha256_file(dst_n)
        chk(src_hash == dst_n_hash, "Hash SHA-256 identique source↔NEXUS : " + rel_path)
        if src_hash != dst_n_hash:
            errors.append("Hash mismatch source↔NEXUS : " + rel_path)
    else:
        errors.append("Fichier manquant sur NEXUS : " + dst_name)
    
    # REPO-STANDARDS
    dst_r = os.path.join(REPO_STD_RULES, dst_name)
    chk(os.path.exists(dst_r), "Fichier existe sur REPO-STANDARDS : " + dst_name)
    if os.path.exists(dst_r):
        dst_r_hash = sha256_file(dst_r)
        chk(src_hash == dst_r_hash, "Hash SHA-256 identique source↔REPO-STANDARDS : " + rel_path)
        if src_hash != dst_r_hash:
            errors.append("Hash mismatch source↔REPO-STANDARDS : " + rel_path)
    else:
        errors.append("Fichier manquant sur REPO-STANDARDS : " + dst_name)
    
    print("    Hash source: " + src_hash[:16] + "...")
    print("    Hash NEXUS:  " + ("OK " + sha256_file(dst_n)[:16] + "..." if os.path.exists(dst_n) else "MANQUANT"))
    print("    Hash REPO-STD: " + ("OK " + sha256_file(dst_r)[:16] + "..." if os.path.exists(dst_r) else "MANQUANT"))
    
    return len([e for e in errors if rel_path in e]) == 0

def main():
    if len(sys.argv) < 2:
        print("Usage: python cross-repo-hash-verifier.py [--all]")
        sys.exit(1)
    
    if sys.argv[1] != "--all":
        print("Usage: python cross-repo-hash-verifier.py --all")
        sys.exit(1)
    
    files = []
    
    # RULES files
    rules_dir = os.path.join(RULES_ROOT, ".kilocode", "rules")
    adr_dir = os.path.join(RULES_ROOT, "ADR")
    nodes_dir = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "nodes")
    branches_dir = os.path.join(RULES_ROOT, ".kilocode", "regulation", "m3-tree", "branches")
    
    for f in sorted(glob.glob(os.path.join(rules_dir, "*.md"))):
        files.append((os.path.join(rules_dir, f), os.path.basename(f), os.path.basename(f)))
    for f in sorted(glob.glob(os.path.join(adr_dir, "*.md"))):
        files.append((os.path.join(adr_dir, f), os.path.basename(f), os.path.basename(f)))
    for f in sorted(glob.glob(os.path.join(nodes_dir, "*.yaml"))):
        files.append((os.path.join(nodes_dir, f), os.path.basename(f), os.path.basename(f)))
    for f in sorted(glob.glob(os.path.join(branches_dir, "*.yaml"))):
        files.append((os.path.join(branches_dir, f), os.path.basename(f), os.path.basename(f)))
    
    # unified-design files
    ud_files = [
        "engineering/contracts/rea-causal-probe.yaml",
        "engineering/flows/rules-nexus-repo-standards.yaml",
        "engineering/m3/m3-specifications.yaml",
        "engineering/schemas/m3-tree-schema.yaml",
        "rules/boot-verified-rule.md",
        "rules/rule-design-engineering-coherence.md",
        "rules/rule-design-propagation-hash.md",
        "skills/skill-gate-g1-checkpoint/SKILL.md",
        "skills/skill-gate-g2-baseline/SKILL.md",
        "skills/skill-gate-g3-explicit-gates/SKILL.md",
        "skills/skill-gate-g4-sub-gates/SKILL.md",
        "skills/skill-gate-g5-rollback/SKILL.md",
        "skills/skill-gate-g6-symbolic-exit-test/SKILL.md",
        "skills/skill-gate-g7-watcher/SKILL.md",
    ]
    for rel_path in ud_files:
        src_path = os.path.join(UD_ROOT, rel_path)
        dst_name = unique_dst_name(rel_path)
        files.append((src_path, rel_path, dst_name))

    # ONTOLOGY files
    onto_files = [
        "concepts/meta.md",
        "concepts/metapoetique.md",
        "concepts/auto-poetique.md",
        "concepts/dax.md",
    ]
    for rel_path in onto_files:
        src_path = os.path.join(ONTOLOGY_ROOT, rel_path)
        dst_name = "ontology__" + unique_dst_name(rel_path)
        files.append((src_path, rel_path, dst_name))
    for rel_path in ud_files:
        src_path = os.path.join(UD_ROOT, rel_path)
        dst_name = unique_dst_name(rel_path)
        files.append((src_path, rel_path, dst_name))
    
    print("=== CROSS-REPO HASH VERIFICATION ===")
    print("  Fichiers à vérifier : " + str(len(files)))
    print()
    
    all_ok = True
    for src_path, rel_path, dst_name in files:
        if not verify_file(src_path, rel_path, dst_name):
            all_ok = False
    
    print("\n=== RÉSUMÉ ===")
    print("  Fichiers vérifiés : " + str(len(files)))
    print("  Vérifications passées : " + str(oks))
    print("  Erreurs : " + str(len(errors)))
    print("  Avertissements : " + str(len(warnings)))
    
    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print("    - " + e)
        sys.exit(1)
    
    if warnings:
        print("\n  AVERTISSEMENTS :")
        for w in warnings:
            print("    - " + w)
    
    if all_ok and len(errors) == 0:
        print("\n✅ TOUS LES FICHIERS SONT COHÉRENTS SUR SOURCE/NEXUS/REPO-STANDARDS")
    else:
        print("\n❌ " + str(len(errors)) + " ERREUR(S) DÉTECTÉE(S)")

if __name__ == "__main__":
    main()
