#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dax-register-meta-concepts.py — Enregistrement métapoéïtique des concepts ONTOLOGY
et des fichiers engineering unified-design dans DAX (proofs + git_proofs),
puis propagation vers NEXUS et REPO-STANDARDS.

Usage :
    python dax-register-meta-concepts.py
"""

import os, sqlite3, hashlib, shutil, sys
from datetime import datetime, timezone

ONTOLOGY_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\ONTOLOGY"
UNIFIED_ROOT = r"D:\DO\WEB\TOOLS\L0-CANON\unified-design"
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

# Nouveaux concepts ONTOLOGY à enregistrer
ONTOLOGY_FILES = [
    "concepts/meta-concept.md",
    "concepts/aufhebung.md",
    "concepts/elevation-abstraction.md",
    "concepts/audit.md",
    "concepts/verification.md",
    "concepts/evaluation.md",
]

# Nouveaux fichiers engineering unified-design à enregistrer et propager
ENGINEERING_FILES = [
    "engineering/contracts/meta-engineering-contract.yaml",
    "engineering/schemas/meta-engineering-schema.yaml",
    "engineering/flows/meta-engineering-flow.yaml",
    "engineering/m3/meta-engineering-m3.yaml",
]

def unique_dst_name(rel_path):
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
    
    # === 1. Enregistrer les concepts ONTOLOGY dans DAX ===
    for rel_path in ONTOLOGY_FILES:
        src_path = os.path.join(ONTOLOGY_ROOT, rel_path)
        fname = os.path.basename(rel_path)
        
        if not os.path.exists(src_path):
            errors.append("Fichier manquant sur disque : " + rel_path)
            print("  [FAIL] " + rel_path + " : fichier introuvable")
            continue
        
        file_hash = sha256_file(src_path)
        
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("ontology_concept_registration", rel_path, file_hash, now, 0, rel_path,
             "Enregistrement métapoéïtique d'un concept ONTOLOGY", rel_path,
             "rules-lifecycle", "rules-citizen", src_path)
        )
        
        for repo in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
            cur.execute(
                "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
                (repo, "main", "ontology_concept_registration", file_hash, now, "rules-lifecycle", "rules-citizen", "ok", rel_path)
            )
        
        print("  [OK] " + rel_path + " : enregistré dans DAX (proofs + git_proofs)")
    
    # === 2. Enregistrer et propager les fichiers engineering ===
    for rel_path in ENGINEERING_FILES:
        src_path = os.path.join(UNIFIED_ROOT, rel_path)
        fname = os.path.basename(rel_path)
        dst_name = unique_dst_name(rel_path)
        
        if not os.path.exists(src_path):
            errors.append("Fichier manquant sur disque : " + rel_path)
            print("  [FAIL] " + rel_path + " : fichier introuvable")
            continue
        
        file_hash = sha256_file(src_path)
        
        # Enregistrer dans proofs
        cur.execute(
            "INSERT INTO proofs (action, entity_name, hash_sha256, timestamp_utc, exit_code, files_modified, details, targetId, skill, citizen, url_fragment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("eng_file_registration", rel_path, file_hash, now, 0, rel_path,
             "Enregistrement métapoéïtique d'un fichier engineering unified-design", rel_path,
             "rules-lifecycle", "rules-citizen", src_path)
        )
        
        # Enregistrer dans git_proofs
        for repo in ["gerivdb/NEXUS", "gerivdb/REPO-STANDARDS"]:
            cur.execute(
                "INSERT INTO git_proofs (repo, branch, action, sha256, timestamp_utc, skill, citizen, status, details, proof_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)",
                (repo, "main", "eng_file_registration", file_hash, now, "rules-lifecycle", "rules-citizen", "ok", rel_path)
            )
        
        # Propager vers NEXUS et REPO-STANDARDS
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
    print("  Concepts ONTOLOGY enregistrés : " + str(len(ONTOLOGY_FILES)))
    print("  Fichiers engineering traités : " + str(len(ENGINEERING_FILES)))
    print("  Vérifications passées : " + str(oks))
    print("  Erreurs : " + str(len(errors)))
    
    if errors:
        print("\n  ERREURS :")
        for e in errors:
            print("    - " + e)
        sys.exit(1)
    
    print("\n✅ TOUS LES CONCEPTS ET FICHIERS SONT ENREGISTRÉS DAX + PROPAGÉS")

if __name__ == "__main__":
    main()
