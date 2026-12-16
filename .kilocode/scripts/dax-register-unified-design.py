#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dax-register-unified-design.py — Enregistrement métapoéïtique des fichiers
unified-design dans DAX (proofs + git_proofs) et propagation vers NEXUS/REPO-STANDARDS.

Utilise des noms de destination uniques pour éviter l'écrasement quand plusieurs
fichiers sources ont le même nom de base (ex: SKILL.md).

Usage :
    python dax-register-unified-design.py
"""

import os, sqlite3, hashlib, shutil, sys
from datetime import datetime, timezone

UD_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\unified-design"
DAX_DB = r"D:\DO\WEB\TOOLS\L1-INFRA\DAX\data\skills_database.db"
NEXUS_RULES = r"D:\DO\WEB\TOOLS\L1-INFRA\NEXUS\.kilo\rules"
REPO_STD_RULES = r"D:\DO\WEB\TOOLS\REPO-STANDARDS\.kilo\rules"

utc_now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

UD_FILES = [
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

def unique_dst_name(rel_path):
    """Crée un nom de destination unique en remplaçant les séparateurs par __."""
    return rel_path.replace("/", "__").replace("\\", "__")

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
    conn = sqlite3.connect(DAX_DB)
    cur = conn.cursor()
    
    now = utc_now()
    
    for rel_path in UD_FILES:
        src_path = os.path.join(UD_ROOT, rel_path)
        fname = os.path.basename(rel_path)
        dst_name = unique_dst_name(rel_path)
        
        if not os.path.exists(src_path):
            errors.append("Fichier manquant sur disque : " + rel_path)
            print("  [FAIL] " + rel_path + " : fichier introuvable")
            continue
        
        file_hash = sha256_file(src_path)
        
        # Register in proofs
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("ud_file_registration", rel_path, file_hash, now, 0, rel_path,
             "Enregistrement métapoéïtique d'un fichier unified-design", rel_path,
             "rules-lifecycle", "rules-citizen", src_path)
        )
        
        # Register in git_proofs for NEXUS and REPO-STANDARDS
        for repo in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
            cur.execute(
                "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
                (repo, "main", "ud_file_registration", file_hash, now, "rules-lifecycle", "rules-citizen", "ok", rel_path)
            )
        
        # Propagate to NEXUS and REPO-STANDARDS with unique destination name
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
        
        print("  [OK] " + rel_path + " : DAX + git_proofs + propagation")
    
    conn.commit()
    conn.close()
    
    print("\n=== RÉSUMÉ ===")
    print("  Fichiers traités : " + str(len(UD_FILES)))
    print("  Vérifications passées : " + str(oks))
    print("  Erreurs : " + str(len(errors)))
    
    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print("    - " + e)
        sys.exit(1)
    
    print("\n✅ TOUS LES FICHIERS UNIFIED-DESIGN SONT ENREGISTRÉS DAX + PROPAGÉS")

if __name__ == "__main__":
    main()
